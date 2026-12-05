#!/usr/bin/env node
// Motion Studio CLI (Bang Motion Architecture, MIT)
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import {
  listTemplates,
  getTemplate,
  getPresets,
  createMotionProject,
  exportVideo,
  exportSnapshots
} from './index.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const args = process.argv.slice(2);
const command = args[0] || 'help';

function parseFlags(rawArgs) {
  const flags = {};
  for (let i = 0; i < rawArgs.length; i++) {
    const a = rawArgs[i];
    if (a.startsWith('--')) {
      const parts = a.slice(2).split('=');
      const key = parts[0];
      const val = parts.length > 1 ? parts[1] : (rawArgs[i + 1] && !rawArgs[i + 1].startsWith('--') ? rawArgs[++i] : true);
      flags[key] = val;
    }
  }
  return flags;
}

const flags = parseFlags(args.slice(1));
const positional = args.slice(1).filter(a => !a.startsWith('--'));

async function main() {
  switch (command) {
    case 'list-templates': {
      const templates = listTemplates();
      console.log(`\n=== Motion Studio Available Templates (${templates.length}) ===\n`);
      for (const t of templates) {
        console.log(`• [${t.category.toUpperCase().padEnd(10)}] ${t.id.padEnd(20)} - ${t.name} (${t.duration}s, ${t.fps}fps)`);
        console.log(`  ${t.description}\n`);
      }
      break;
    }

    case 'list-presets': {
      const presets = getPresets();
      console.log(`\n=== Motion Studio Design Presets ===\n`);
      if (presets.styles) {
        console.log(`Styles (${presets.styles.length}):`);
        presets.styles.forEach(s => console.log(`  • ${s.id.padEnd(20)}: ${s.name} (${s.goodFor})`));
      }
      if (presets.openerConcepts) {
        console.log(`\nOpener Concepts (${presets.openerConcepts.length}):`);
        presets.openerConcepts.forEach(o => console.log(`  • #${String(o.id).padStart(2, ' ')} ${o.name.padEnd(28)} [${o.category}]`));
      }
      if (presets.explainerStyles) {
        console.log(`\nExplainer Styles (${presets.explainerStyles.length}):`);
        presets.explainerStyles.forEach(e => console.log(`  • ${e.id.padEnd(20)}: ${e.name} (${e.bestFor})`));
      }
      break;
    }

    case 'create': {
      const projectName = positional[0];
      if (!projectName) {
        console.error('Error: Please specify a project name. Example: node cli.js create my-promo --template=promo');
        process.exit(1);
      }
      const templateId = flags.template || 'opener';
      let parameters = {};
      if (flags.params) {
        try {
          parameters = JSON.parse(flags.params);
        } catch (e) {
          console.error('Error parsing --params JSON:', e.message);
          process.exit(1);
        }
      }

      console.log(`Scaffolding motion project '${projectName}' from template '${templateId}'...`);
      const result = createMotionProject({ projectName, templateId, parameters });
      console.log(`Project created successfully!`);
      console.log(`Folder: ${result.projectFolder}`);
      console.log(`Entry:  ${result.indexPath}`);
      break;
    }

    case 'preview': {
      const target = positional[0] || 'projects/demo/index.html';
      const capturePath = path.join(__dirname, 'renderer/capture.mjs');
      const { spawn } = await import('node:child_process');
      const proc = spawn('node', [capturePath, 'preview', path.resolve(target)], { stdio: 'inherit' });
      break;
    }

    case 'render': {
      const target = positional[0];
      if (!target) {
        console.error('Error: Please specify an HTML path or project directory to render.');
        process.exit(1);
      }

      let htmlPath = path.resolve(target);
      if (fs.existsSync(htmlPath) && fs.statSync(htmlPath).isDirectory()) {
        htmlPath = path.join(htmlPath, 'index.html');
      }

      const outName = flags.output || `${path.basename(path.dirname(htmlPath))}.mp4`;
      const fps = Number(flags.fps || 30);
      const scale = Number(flags.scale || 1.0);
      const isDraft = Boolean(flags.draft);
      const audio = flags.audio || null;

      console.log(`Rendering: ${htmlPath} -> ${outName}`);
      const res = await exportVideo({
        htmlPath,
        outputPath: outName,
        fps,
        scale,
        audioPath: audio,
        draft: isDraft
      });
      console.log(`Master render complete: ${res.outputPath}`);
      break;
    }

    case 'snap': {
      const target = positional[0];
      if (!target) {
        console.error('Error: Please specify an HTML path or project directory.');
        process.exit(1);
      }

      let htmlPath = path.resolve(target);
      if (fs.existsSync(htmlPath) && fs.statSync(htmlPath).isDirectory()) {
        htmlPath = path.join(htmlPath, 'index.html');
      }

      const outDir = flags.output || null;
      const times = flags.times ? flags.times.split(',').map(Number) : [1.0, 3.5, 7.0];

      console.log(`Capturing snapshots from: ${htmlPath}`);
      const res = await exportSnapshots({
        htmlPath,
        outputDir: outDir,
        timestamps: times
      });
      console.log(`Snapshots saved to: ${res.outputDir}`);
      break;
    }

    case 'help':
    default: {
      console.log(`
Motion Studio CLI (Bang Motion Engine, MIT)
Usage:
  node motion-engine/cli.js list-templates
  node motion-engine/cli.js list-presets
  node motion-engine/cli.js create <projectName> --template=<id> [--params='{"k":"v"}']
  node motion-engine/cli.js preview <projectOrHtmlPath>
  node motion-engine/cli.js render <projectOrHtmlPath> [--output=name.mp4] [--fps=30] [--scale=1.0] [--draft]
  node motion-engine/cli.js snap <projectOrHtmlPath> [--output=dir] [--times=1.0,3.5,7.0]
`);
      break;
    }
  }
}

main().catch(err => {
  console.error('Fatal CLI Error:', err);
  process.exit(1);
});
