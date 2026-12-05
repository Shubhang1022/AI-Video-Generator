// Motion Studio Capture & Render Engine (Bang Motion Architecture, MIT)
// Native Node.js 22+ headless Chrome CDP runner without third-party npm dependencies.
import { spawn, spawnSync } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Chrome binary discovery across Windows, macOS, Linux
const CHROME_CANDIDATES = [
  process.env.CHROME,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  path.join(process.env.LOCALAPPDATA || '', 'Google/Chrome/Application/chrome.exe'),
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/usr/bin/google-chrome',
  '/usr/bin/google-chrome-stable',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser'
];

const CHROME = CHROME_CANDIDATES.find(p => p && fs.existsSync(p));
const sleep = ms => new Promise(r => setTimeout(r, ms));

const MIME_MAP = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
  '.ttf': 'font/ttf',
  '.mp4': 'video/mp4',
  '.wav': 'audio/wav',
  '.mp3': 'audio/mpeg'
};

function startEphemeralServer(rootDir, port = 0) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      try {
        const rawUrl = req.url.split('?')[0];
        const safePath = path.normalize(decodeURIComponent(rawUrl)).replace(/^(\.\.[\/\\])+/, '');
        let filePath = path.join(rootDir, safePath === '/' ? 'index.html' : safePath);

        if (!fs.existsSync(filePath)) {
          // Fallback check in motion-engine root for styles/vendor assets if requested
          const motionEngineRoot = path.resolve(__dirname, '..');
          const altPath = path.join(motionEngineRoot, safePath);
          if (fs.existsSync(altPath)) {
            filePath = altPath;
          }
        }

        if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
          res.writeHead(404, { 'Content-Type': 'text/plain' });
          res.end('404 Not Found');
          return;
        }

        const ext = path.extname(filePath).toLowerCase();
        res.writeHead(200, {
          'Content-Type': MIME_MAP[ext] || 'application/octet-stream',
          'Cache-Control': 'no-store, no-cache, must-revalidate',
          'Access-Control-Allow-Origin': '*'
        });
        fs.createReadStream(filePath).pipe(res);
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'text/plain' });
        res.end('Server error: ' + err.message);
      }
    });

    server.listen(port, '127.0.0.1', () => {
      resolve(server);
    });
    server.on('error', reject);
  });
}

async function launchCdpSession(targetUrl, width = 1920, height = 1080, scale = 1.0) {
  if (!CHROME) {
    throw new Error('Google Chrome or Edge not found. Please install Chrome or set CHROME environment variable.');
  }

  const profileDir = fs.mkdtempSync(path.join(os.tmpdir(), 'motion-chrome-'));
  const chromeProc = spawn(CHROME, [
    '--headless=new',
    '--remote-debugging-port=0',
    `--user-data-dir=${profileDir}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--hide-scrollbars',
    `--window-size=${width},${height}`,
    '--enable-gpu',
    '--use-gl=angle',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
    '--disable-background-timer-throttling',
    '--disable-renderer-backgrounding',
    'about:blank'
  ], { stdio: 'ignore' });

  // Wait for DevToolsActivePort
  let dbgPort = null;
  for (let i = 0; i < 200; i++) {
    try {
      const portFile = path.join(profileDir, 'DevToolsActivePort');
      if (fs.existsSync(portFile)) {
        dbgPort = fs.readFileSync(portFile, 'utf8').split('\n')[0].trim();
        if (dbgPort) break;
      }
    } catch {}
    await sleep(100);
  }

  if (!dbgPort) {
    throw new Error('Timed out waiting for Chrome DevTools port');
  }

  // Create page target
  console.log(`[CDP] Connecting to Chrome port ${dbgPort}...`);
  const newTargetUrl = `http://127.0.0.1:${dbgPort}/json/new?${encodeURIComponent(targetUrl)}`;
  const resp = await fetch(newTargetUrl, { method: 'PUT' });
  const target = await resp.json();
  console.log(`[CDP] Page target created: ${target.webSocketDebuggerUrl}`);

  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => {
    ws.onopen = res;
    ws.onerror = rej;
  });
  console.log(`[CDP] WebSocket connected.`);

  let msgId = 0;
  const pending = new Map();
  const consoleLogs = [];

  ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) reject(new Error(msg.error.message));
      else resolve(msg.result);
    } else if (msg.method === 'Runtime.consoleAPICalled') {
      const text = (msg.params.args || []).map(a => a.value ?? a.description ?? '').join(' ');
      if (msg.params.type === 'error') consoleLogs.push(`[CONSOLE.ERROR] ${text}`);
    } else if (msg.method === 'Runtime.exceptionThrown') {
      const desc = msg.params.exceptionDetails?.exception?.description || msg.params.exceptionDetails?.text;
      consoleLogs.push(`[EXCEPTION] ${desc}`);
    }
  };

  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++msgId;
    pending.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params }));
  });

  const evaluate = async (expression) => {
    const res = await send('Runtime.evaluate', {
      expression,
      returnByValue: true,
      awaitPromise: true
    });
    if (res.exceptionDetails) {
      throw new Error(res.exceptionDetails.exception?.description || res.exceptionDetails.text);
    }
    return res.result ? res.result.value : undefined;
  };

  await send('Runtime.enable');
  await send('Page.enable');

  // Set device metrics override for resolution and scale
  await send('Emulation.setDeviceMetricsOverride', {
    width: Math.round(width * scale),
    height: Math.round(height * scale),
    deviceScaleFactor: 1,
    mobile: false
  });

  console.log('[CDP] Waiting for window.OPENER.ready...');
  // Wait for window.OPENER ready state
  let isReady = false;
  for (let i = 0; i < 300; i++) {
    try {
      const ready = await evaluate(`Boolean(window.OPENER && window.OPENER.ready)`);
      if (ready) {
        isReady = true;
        console.log(`[CDP] window.OPENER.ready verified in ${i * 100}ms.`);
        break;
      }
    } catch {}
    await sleep(100);
  }

  if (!isReady) {
    throw new Error(`Failed to initialize motion scene: window.OPENER.ready did not become true.\nLogs:\n${consoleLogs.join('\n')}`);
  }

  // Pause timeline at t=0
  await evaluate(`if (window.OPENER && window.OPENER.tl) { window.OPENER.tl.pause(0); } true;`);

  const captureFrameBuffer = async (time) => {
    await evaluate(`
      (async function(t) {
        if (window.OPENER.seekFrame) {
          await window.OPENER.seekFrame(t);
        } else if (window.OPENER.seek) {
          window.OPENER.seek(t);
        } else if (window.OPENER.tl) {
          window.OPENER.tl.time(t);
        }
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        return true;
      })(${time});
    `);

    const result = await send('Page.captureScreenshot', {
      format: 'jpeg',
      quality: 92,
      clip: {
        x: 0,
        y: 0,
        width: Math.round(width * scale),
        height: Math.round(height * scale),
        scale: 1
      }
    });

    return Buffer.from(result.data, 'base64');
  };

  const close = () => {
    try { ws.close(); } catch {}
    try { chromeProc.kill(); } catch {}
    try { fs.rmSync(profileDir, { recursive: true, force: true }); } catch {}
  };

  return { evaluate, captureFrameBuffer, consoleLogs, send, close };
}

// CLI Execution Handlers
export async function runCaptureCli() {
  const args = process.argv.slice(2);
  const flags = new Set(args.filter(a => a.startsWith('--')));
  const positional = args.filter(a => !a.startsWith('--'));

  const command = positional[0] || 'help';

  if (command === 'help' || !command) {
    console.log(`
Motion Studio Capture CLI (Bang Motion Architecture)
Usage:
  node capture.mjs check <htmlPath>
  node capture.mjs snap <htmlPath> <outputDir> <timestamps> [--scale 1.0]
  node capture.mjs video <htmlPath> <outputMp4> [--fps 30] [--scale 1.0] [--audio <path>] [--draft]
  node capture.mjs preview <htmlPath> [--port 5178]
`);
    return;
  }

  if (command === 'preview') {
    const htmlPath = path.resolve(positional[1] || 'index.html');
    const rootDir = fs.statSync(htmlPath).isDirectory() ? htmlPath : path.dirname(htmlPath);
    const fileName = fs.statSync(htmlPath).isDirectory() ? 'index.html' : path.basename(htmlPath);
    const port = 5178;
    const server = await startEphemeralServer(rootDir, port);
    console.log(`Motion Studio Preview Server: http://127.0.0.1:${port}/${fileName}?debug=1`);
    console.log(`Press Ctrl+C to stop server.`);
    return;
  }

  const htmlPath = path.resolve(positional[1] || 'index.html');
  if (!fs.existsSync(htmlPath)) {
    console.error(`Error: File not found: ${htmlPath}`);
    process.exit(1);
  }

  const rootDir = fs.statSync(htmlPath).isDirectory() ? htmlPath : path.dirname(htmlPath);
  const fileName = fs.statSync(htmlPath).isDirectory() ? 'index.html' : path.basename(htmlPath);

  // Parse flags
  const scale = Number(Array.from(flags).find(f => f.startsWith('--scale='))?.split('=')[1] || 1.0);
  const fps = Number(Array.from(flags).find(f => f.startsWith('--fps='))?.split('=')[1] || 30);
  const audioFlag = Array.from(flags).find(f => f.startsWith('--audio='))?.split('=')[1];
  const isDraft = flags.has('--draft');

  const server = await startEphemeralServer(rootDir, 0);
  const port = server.address().port;
  const targetUrl = `http://127.0.0.1:${port}/${fileName}?clean=1`;

  let session;
  try {
    session = await launchCdpSession(targetUrl, 1920, 1080, isDraft ? 0.5 : scale);
    const openerMeta = await session.evaluate(`
      ({
        duration: window.OPENER.DURATION || 10.0,
        width: window.OPENER.W || 1920,
        height: window.OPENER.H || 1080
      })
    `);

    const duration = openerMeta.duration;

    if (command === 'check') {
      console.log(`[CHECK OK] Scene duration: ${duration.toFixed(2)}s, Dimensions: ${openerMeta.width}x${openerMeta.height}`);
      if (session.consoleLogs.length) {
        console.warn(`Warnings/Logs:\n${session.consoleLogs.join('\n')}`);
      } else {
        console.log(`0 console errors detected.`);
      }
    } else if (command === 'snap') {
      const outDir = path.resolve(positional[2] || 'snapshots');
      const timeStampsStr = positional[3] || '1.0,3.5,7.0';
      const timestamps = timeStampsStr.split(',').map(s => Number(s.trim())).filter(n => !isNaN(n));

      fs.mkdirSync(outDir, { recursive: true });
      console.log(`Capturing snapshots for timestamps: [${timestamps.join(', ')}] -> ${outDir}`);

      for (const t of timestamps) {
        const clampedT = Math.max(0, Math.min(t, duration));
        const buf = await session.captureFrameBuffer(clampedT);
        const outFileName = `snap_t${clampedT.toFixed(2).replace('.', '_')}.jpg`;
        fs.writeFileSync(path.join(outDir, outFileName), buf);
        console.log(`Saved: ${outFileName}`);
      }
    } else if (command === 'video') {
      const rawOut = positional[2] || 'Output/videos/motion_output.mp4';
      const outMp4 = path.resolve(rawOut);
      fs.mkdirSync(path.dirname(outMp4), { recursive: true });

      const totalFrames = Math.round(duration * fps);
      console.log(`Rendering Video: ${totalFrames} frames @ ${fps} fps (${duration}s)`);
      console.log(`Output: ${outMp4}`);

      const audioFile = audioFlag ? path.resolve(audioFlag) : null;
      const hasAudio = audioFile && fs.existsSync(audioFile);

      const ffmpegArgs = [
        '-v', 'error',
        '-y',
        '-f', 'image2pipe',
        '-framerate', String(fps),
        '-i', '-',
        ...(hasAudio
          ? ['-i', audioFile, '-map', '0:v', '-map', '1:a']
          : ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-map', '0:v', '-map', '1:a']),
        '-c:v', 'libx264',
        '-preset', isDraft ? 'ultrafast' : 'medium',
        '-crf', isDraft ? '26' : '17',
        '-pix_fmt', 'yuv420p',
        '-c:a', 'aac',
        '-b:a', '192k',
        '-shortest',
        '-movflags', '+faststart',
        outMp4
      ];

      const ff = spawn('ffmpeg', ffmpegArgs, { stdio: ['pipe', 'inherit', 'inherit'] });
      const startTime = Date.now();

      for (let i = 0; i < totalFrames; i++) {
        const t = i / fps;
        const buf = await session.captureFrameBuffer(t);
        if (!ff.stdin.write(buf)) {
          await new Promise(r => ff.stdin.once('drain', r));
        }
        if (i % 30 === 0 || i === totalFrames - 1) {
          const pct = Math.round(((i + 1) / totalFrames) * 100);
          process.stdout.write(`\rProgress: ${i + 1}/${totalFrames} frames (${pct}%)`);
        }
      }

      ff.stdin.end();
      await new Promise((resolve, reject) => {
        ff.on('close', code => (code === 0 ? resolve() : reject(new Error(`FFmpeg exited with code ${code}`))));
        ff.on('error', reject);
      });

      const elapsed = ((Date.now() - startTime) / 1000).toFixed(1);
      console.log(`\nExport complete in ${elapsed}s -> ${outMp4}`);
    }
  } finally {
    if (session) session.close();
    try { server.closeAllConnections?.(); } catch {}
    server.close();
  }
}

// Auto-run if executed directly
const isDirectRun = process.argv[1] && path.resolve(process.argv[1]).toLowerCase() === path.resolve(fileURLToPath(import.meta.url)).toLowerCase();
console.log('Capture script loaded. isDirectRun:', isDirectRun);
if (isDirectRun) {
  runCaptureCli()
    .then(() => process.exit(0))
    .catch(err => {
      console.error('Capture error:', err);
      process.exit(1);
    });
}
