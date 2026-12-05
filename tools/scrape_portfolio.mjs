import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const URL = 'https://shubhang-alpha.vercel.app/';
const OUT_DIR = path.resolve('projects/shubhang-portfolio-film/assets/website_captures');

fs.mkdirSync(OUT_DIR, { recursive: true });

async function inspectPortfolio() {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'chrome-portfolio-'));
  const cp = spawn(CHROME, [
    '--headless=new',
    '--remote-debugging-port=0',
    `--user-data-dir=${prof}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--window-size=1920,1080',
    'about:blank'
  ]);

  let dbgPort = null;
  for (let i = 0; i < 30; i++) {
    try {
      const portFile = path.join(prof, 'DevToolsActivePort');
      if (fs.existsSync(portFile)) {
        dbgPort = fs.readFileSync(portFile, 'utf8').split('\n')[0].trim();
        if (dbgPort) break;
      }
    } catch {}
    await new Promise(r => setTimeout(r, 200));
  }

  if (!dbgPort) throw new Error('Chrome did not start');

  const newResp = await fetch(`http://127.0.0.1:${dbgPort}/json/new?${encodeURIComponent(URL)}`, { method: 'PUT' });
  const target = await newResp.json();
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

  let msgId = 0;
  const pending = new Map();
  ws.onmessage = (e) => {
    const msg = JSON.parse(e.data);
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    }
  };

  const send = (method, params = {}) => new Promise((resolve) => {
    const id = ++msgId;
    pending.set(id, resolve);
    ws.send(JSON.stringify({ id, method, params }));
  });

  await send('Page.enable');
  await send('Runtime.enable');

  console.log('Navigated to', URL, 'waiting for load...');
  await new Promise(r => setTimeout(r, 5000)); // wait for network idle and React hydrate

  // Evaluate site content
  const siteData = await send('Runtime.evaluate', {
    expression: `
      (function() {
        const title = document.title;
        const allText = document.body.innerText;
        
        // Extract project cards
        const projects = [];
        const headings = Array.from(document.querySelectorAll('h1, h2, h3, h4, h5, h6'));
        
        // Extract all images
        const images = Array.from(document.querySelectorAll('img')).map(img => ({
          src: img.src,
          alt: img.alt,
          w: img.naturalWidth || img.width,
          h: img.naturalHeight || img.height
        }));

        // Extract all links
        const links = Array.from(document.querySelectorAll('a')).map(a => ({
          text: a.innerText.trim(),
          href: a.href
        })).filter(l => l.href && !l.href.startsWith('javascript'));

        return {
          title,
          images,
          links,
          textExcerpt: allText.slice(0, 3000),
          headings: headings.map(h => ({ tag: h.tagName, text: h.innerText.trim() }))
        };
      })()
    `,
    returnByValue: true
  });

  const parsed = siteData.result?.result?.value || {};
  console.log('Site Title:', parsed.title);
  console.log('Headings:', parsed.headings);
  console.log('Images found:', parsed.images?.length);
  console.log('Links found:', parsed.links?.length);

  fs.writeFileSync(
    path.join(OUT_DIR, 'extracted_site_data.json'),
    JSON.stringify(parsed, null, 2),
    'utf8'
  );

  // Take full viewport screenshot
  const screenshot = await send('Page.captureScreenshot', {
    format: 'png',
    clip: { x: 0, y: 0, width: 1920, height: 1080, scale: 1 }
  });
  if (screenshot.result?.data) {
    fs.writeFileSync(path.join(OUT_DIR, 'hero_1920x1080.png'), Buffer.from(screenshot.result.data, 'base64'));
    console.log('Saved hero_1920x1080.png');
  }

  // Scroll down and capture sections
  const scrollTops = [600, 1200, 1800, 2400, 3200, 4000];
  for (let idx = 0; idx < scrollTops.length; idx++) {
    const y = scrollTops[idx];
    await send('Runtime.evaluate', { expression: `window.scrollTo(0, ${y});` });
    await new Promise(r => setTimeout(r, 600));
    const snap = await send('Page.captureScreenshot', {
      format: 'png',
      clip: { x: 0, y: 0, width: 1920, height: 1080, scale: 1 }
    });
    if (snap.result?.data) {
      fs.writeFileSync(path.join(OUT_DIR, `scroll_section_${idx + 1}_y${y}.png`), Buffer.from(snap.result.data, 'base64'));
      console.log(`Saved scroll_section_${idx + 1}_y${y}.png`);
    }
  }

  ws.close();
  cp.kill();
  try { fs.rmSync(prof, { recursive: true, force: true }); } catch(e){}
  console.log('Inspection complete. Assets saved to', OUT_DIR);
}

inspectPortfolio().catch(err => {
  console.error('Scrape error:', err);
  process.exit(1);
});

