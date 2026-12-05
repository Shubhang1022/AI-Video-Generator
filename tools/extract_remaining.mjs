import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const URL = 'https://shubhang-alpha.vercel.app/';
const OUT_DIR = path.resolve('projects/shubhang-portfolio-film/assets/website_captures');

async function extractRemaining() {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'chrome-portfolio-rem-'));
  const cp = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`, 'about:blank']);

  let dbgPort = null;
  for (let i = 0; i < 30; i++) {
    try {
      const portFile = path.join(prof, 'DevToolsActivePort');
      if (fs.existsSync(portFile)) { dbgPort = fs.readFileSync(portFile, 'utf8').split('\n')[0].trim(); if (dbgPort) break; }
    } catch {}
    await new Promise(r => setTimeout(r, 200));
  }

  const newResp = await fetch(`http://127.0.0.1:${dbgPort}/json/new?${encodeURIComponent(URL)}`, { method: 'PUT' });
  const target = await newResp.json();
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

  let msgId = 0;
  const pending = new Map();
  ws.onmessage = (e) => {
    const msg = JSON.parse(e.data);
    if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
  };
  const send = (method, params = {}) => new Promise(resolve => {
    const id = ++msgId; pending.set(id, resolve); ws.send(JSON.stringify({ id, method, params }));
  });

  await send('Page.enable');
  await send('Runtime.enable');
  await new Promise(r => setTimeout(r, 4000));

  const fullTextResp = await send('Runtime.evaluate', {
    expression: 'document.body.innerText',
    returnByValue: true
  });

  fs.writeFileSync(path.join(OUT_DIR, 'full_site_text.txt'), fullTextResp.result?.result?.value || '', 'utf8');
  console.log('Saved full_site_text.txt (length:', (fullTextResp.result?.result?.value || '').length, ')');

  ws.close(); cp.kill();
  try { fs.rmSync(prof, { recursive: true, force: true }); } catch(e){}
}

extractRemaining().catch(console.error);

