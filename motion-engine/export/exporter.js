// Motion Studio Exporter (Bang Motion Engine, MIT)
// Manages export workflows, output directory policies, and format conversion.
import { spawn } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const CAPTURE_SCRIPT = path.resolve(__dirname, '../renderer/capture.mjs');

// Standard output directories adhering strictly to AGENTS.md
const STUDIO_ROOT = path.resolve(__dirname, '../../');
export const OUTPUT_PATHS = {
  VIDEOS: path.join(STUDIO_ROOT, 'Output/videos'),
  DOCS: path.join(STUDIO_ROOT, 'Output/doc'),
  COVERS: path.join(STUDIO_ROOT, 'Output/cover pages')
};

// Ensure standard output paths exist
for (const p of Object.values(OUTPUT_PATHS)) {
  fs.mkdirSync(p, { recursive: true });
}

/**
 * Resolves safe output path respecting AGENTS.md destination rules.
 */
export function resolveSafeOutputPath(filename, type = 'video') {
  const base = path.basename(filename);
  if (type === 'video') return path.join(OUTPUT_PATHS.VIDEOS, base);
  if (type === 'cover' || type === 'snapshot') return path.join(OUTPUT_PATHS.COVERS, base);
  return path.join(OUTPUT_PATHS.DOCS, base);
}

/**
 * Exports motion scene to an MP4 video file.
 */
export function exportVideo({
  htmlPath,
  outputPath = 'motion_render.mp4',
  fps = 30,
  scale = 1.0,
  audioPath = null,
  draft = false
}) {
  return new Promise((resolve, reject) => {
    const finalOut = path.isAbsolute(outputPath)
      ? outputPath
      : resolveSafeOutputPath(outputPath, 'video');

    fs.mkdirSync(path.dirname(finalOut), { recursive: true });

    const args = [
      CAPTURE_SCRIPT,
      'video',
      path.resolve(htmlPath),
      finalOut,
      `--fps=${fps}`,
      `--scale=${scale}`
    ];

    if (draft) args.push('--draft');
    if (audioPath) args.push(`--audio=${path.resolve(audioPath)}`);

    const proc = spawn('node', args, { stdio: 'inherit' });

    proc.on('close', code => {
      if (code === 0) resolve({ success: true, outputPath: finalOut });
      else reject(new Error(`Capture script exited with error code ${code}`));
    });
    proc.on('error', reject);
  });
}

/**
 * Captures keyframe snapshots from the motion scene.
 */
export function exportSnapshots({
  htmlPath,
  outputDir = null,
  timestamps = [1.0, 3.5, 7.0],
  scale = 1.0
}) {
  return new Promise((resolve, reject) => {
    const finalDir = outputDir
      ? path.resolve(outputDir)
      : OUTPUT_PATHS.COVERS;

    fs.mkdirSync(finalDir, { recursive: true });

    const args = [
      CAPTURE_SCRIPT,
      'snap',
      path.resolve(htmlPath),
      finalDir,
      timestamps.join(','),
      `--scale=${scale}`
    ];

    const proc = spawn('node', args, { stdio: 'inherit' });

    proc.on('close', code => {
      if (code === 0) resolve({ success: true, outputDir: finalDir });
      else reject(new Error(`Snapshot capture exited with error code ${code}`));
    });
    proc.on('error', reject);
  });
}

