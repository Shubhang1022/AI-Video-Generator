import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const WORKSPACE_ROOT = 'E:\\Shubhang\\ANTIGRAVITY AI VIDEOS';
const TPL_ROOT = path.join(WORKSPACE_ROOT, '.agents', 'skills', 'roblox-shorts-v3.8', 'template');
const AUDITIONS_DIR = path.join(WORKSPACE_ROOT, 'Output', 'doc', 'zero_power_v38_redesign', 'auditions');

function loadElevenLabsKey() {
  const raw = fs.readFileSync(path.join(WORKSPACE_ROOT, '.env'), 'utf8');
  for (const line of raw.split(/\r?\n/)) {
    const t = line.trim();
    if (!t || t.startsWith('#')) continue;
    const eq = t.indexOf('=');
    if (eq === -1) continue;
    if (t.slice(0, eq).trim() === 'ELEVENLABS_API_KEY') {
      return t.slice(eq + 1).trim().replace(/^['"]|['"]$/g, '');
    }
  }
  throw new Error('ELEVENLABS_API_KEY missing');
}

async function synthWithTimestamps(outStem, voiceId, text, voiceSettings) {
  const outMp3 = path.join(AUDITIONS_DIR, `${outStem}.mp3`);
  const outJson = path.join(AUDITIONS_DIR, `${outStem}_align.json`);
  if (fs.existsSync(outMp3) && fs.existsSync(outJson)) {
    return JSON.parse(fs.readFileSync(outJson, 'utf8'));
  }
  const key = loadElevenLabsKey();
  const res = await fetch(
    `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}/with-timestamps?output_format=mp3_44100_128`,
    {
      method: 'POST',
      headers: { 'xi-api-key': key, 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, model_id: 'eleven_v3', voice_settings: voiceSettings }),
    }
  );
  if (!res.ok) throw new Error(`ElevenLabs ${res.status}: ${await res.text()}`);
  const data = await res.json();
  fs.writeFileSync(outMp3, Buffer.from(data.audio_base64, 'base64'));
  fs.writeFileSync(outJson, JSON.stringify({ text, alignment: data.alignment }, null, 2));
  return { text, alignment: data.alignment };
}

function alignToWords(alignment, fallbackText) {
  const chars = alignment.characters || [];
  const starts = alignment.character_start_times_seconds || [];
  const ends = alignment.character_end_times_seconds || [];
  const words = [];
  let cur = '';
  let wStart = null;
  let wEnd = null;
  let inTag = false;
  for (let i = 0; i < chars.length; i++) {
    const ch = chars[i];
    if (ch === '[') { inTag = true; continue; }
    if (ch === ']') { inTag = false; continue; }
    if (inTag) continue;
    if (/\s/.test(ch)) {
      if (cur) { words.push({ word: cur, start: wStart, end: wEnd }); cur = ''; wStart = null; }
    } else {
      if (wStart === null) wStart = starts[i] ?? 0;
      wEnd = ends[i] ?? wStart;
      cur += ch;
    }
  }
  if (cur) words.push({ word: cur, start: wStart, end: wEnd });
  return words;
}

// Re-request timestamps only for Chris + Charlie if alignment wasn't saved earlier?
// Wait: DO NOT burn extra ElevenLabs credits! For existing Chris + Charlie MP3s we get exact duration with ffprobe & build clean syllable-proportional word timings (no extra API call!), and use exact ElevenLabs alignment for Eli!
function probeDuration(filePath) {
  const out = execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', filePath], { encoding: 'utf8' });
  return parseFloat(out.trim());
}

function proportionalWords(displayText, dur) {
  const tokens = displayText.split(/\s+/).filter(Boolean);
  const weights = tokens.map((w) => Math.max(2, w.replace(/[^a-zA-Z0-9]/g, '').length));
  const total = weights.reduce((a, b) => a + b, 0);
  const speakDur = Math.max(0.4, dur - 0.12);
  let cur = 0.04;
  return tokens.map((word, idx) => {
    const wDur = (weights[idx] / total) * speakDur;
    const item = { word, start: +cur.toFixed(3), end: +(cur + wDur).toFixed(3) };
    cur += wDur;
    return item;
  });
}

async function main() {
  const eliAlign = await synthWithTimestamps(
    'char_eli_open_v3',
    'bIHbv24MWmeRgasZH58o',
    "Today's my sixteenth birthday—I can't wait!",
    { stability: 0.0, similarity_boost: 0.78, style: 0.35, use_speaker_boost: true, speed: 1.05 }
  );

  // Also grab exact trimmed WAV durations of Chris & Noah (trimming leading/trailing silence)
  const previewDir = path.join(WORKSPACE_ROOT, 'Output', 'doc', 'zero_power_v38_redesign', 'preview_stems');
  fs.mkdirSync(previewDir, { recursive: true });

  const chrisMp3 = path.join(AUDITIONS_DIR, 'narrator_02_chris_v3.mp3');
  const eliMp3 = path.join(AUDITIONS_DIR, 'char_eli_open_v3.mp3');
  const noahMp3 = path.join(AUDITIONS_DIR, 'char_noah_charlie_v3.mp3');

  // Exact start offsets with clean breathing space and zero line collision
  const clips = [
    { id: 'line1_narrator', src: chrisMp3, offset: 1.55, speaker: 'narrator', display: 'In this town, the number on your hand decides your whole life.', trimStart: 0.0, trimEnd: 0.10 },
    { id: 'line2_eli', src: eliMp3, offset: 5.55, speaker: 'eli', display: "Today's my sixteenth birthday—I can't wait!", trimStart: 0.05, trimEnd: 0.15, align: eliAlign.alignment },
    { id: 'line3_noah', src: noahMp3, offset: 9.45, speaker: 'noah', display: "Bro, last year you couldn't even open a pickle jar!", trimStart: 0.0, trimEnd: 0.05, speechLead: 0.65 },
  ];

  const lines = [];
  for (const c of clips) {
    const wavOut = path.join(previewDir, `${c.id}.wav`);
    const rawDur = probeDuration(c.src);
    const ss = c.trimStart || 0;
    const keepDur = Math.max(0.5, rawDur - ss - (c.trimEnd || 0));
    execFileSync('ffmpeg', [
      '-y', '-loglevel', 'error', '-ss', ss.toFixed(3), '-i', c.src,
      '-t', keepDur.toFixed(3),
      '-af', 'highpass=f=80,afade=t=out:st=' + Math.max(0, keepDur - 0.06).toFixed(3) + ':d=0.06,loudnorm=I=-16:TP=-1.5:LRA=9',
      '-ar', '48000', '-ac', '2', wavOut,
    ], { stdio: 'inherit' });

    const dur = probeDuration(wavOut);
    let relWords;
    if (c.align) {
      relWords = alignToWords(c.align, c.display);
    } else if (c.speechLead) {
      const talkDur = Math.max(0.5, dur - c.speechLead);
      relWords = proportionalWords(c.display, talkDur).map((w) => ({
        word: w.word,
        start: +(w.start + c.speechLead).toFixed(3),
        end: +(w.end + c.speechLead).toFixed(3),
      }));
    } else {
      relWords = proportionalWords(c.display, dur);
    }

    const absWords = relWords.map((w) => ({
      word: w.word,
      start: +(c.offset + w.start).toFixed(3),
      end: +(c.offset + Math.min(dur, w.end)).toFixed(3),
    }));

    lines.push({
      id: c.id,
      speaker: c.speaker,
      text: c.display,
      start: +c.offset.toFixed(3),
      end: +(c.offset + dur).toFixed(3),
      words: absWords,
      wav: wavOut,
    });
    console.log(`${c.id}: ${c.offset.toFixed(2)}s -> ${(c.offset + dur).toFixed(2)}s (${c.speaker})`);
  }

  // Write timing.json in template/voice
  fs.mkdirSync(path.join(TPL_ROOT, 'voice'), { recursive: true });
  const timing = { fps: 30, duration: 13.5, lines: lines.map(({ wav, ...rest }) => rest) };
  fs.writeFileSync(path.join(TPL_ROOT, 'voice', 'timing.json'), JSON.stringify(timing, null, 2));

  // Build separate Narration + Dialogue stems + Ambience + Music + SFX mix
  const narWav = path.join(previewDir, 'stem_narration.wav');
  const dlgWav = path.join(previewDir, 'stem_dialogue.wav');
  const ambWav = path.join(previewDir, 'stem_ambience.wav');
  const musWav = path.join(previewDir, 'stem_music.wav');
  const sfxWav = path.join(previewDir, 'stem_sfx.wav');
  const mixWav = path.join(previewDir, 'preview_mix.wav');
  const durStr = '13.500';

  // Narration stem
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-f', 'lavfi', '-i', `anullsrc=r=48000:cl=stereo:d=${durStr}`,
    '-i', lines[0].wav,
    '-filter_complex', `[1:a]adelay=${Math.round(lines[0].start * 1000)}|${Math.round(lines[0].start * 1000)}[n1];[0:a][n1]amix=inputs=2:duration=first:normalize=0`,
    narWav,
  ], { stdio: 'inherit' });

  // Dialogue stem (Eli + Noah)
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-f', 'lavfi', '-i', `anullsrc=r=48000:cl=stereo:d=${durStr}`,
    '-i', lines[1].wav,
    '-i', lines[2].wav,
    '-filter_complex',
    `[1:a]adelay=${Math.round(lines[1].start * 1000)}|${Math.round(lines[1].start * 1000)}[d1];` +
    `[2:a]adelay=${Math.round(lines[2].start * 1000)}|${Math.round(lines[2].start * 1000)}[d2];` +
    `[0:a][d1][d2]amix=inputs=3:duration=first:normalize=0`,
    dlgWav,
  ], { stdio: 'inherit' });

  // Ambience stem (city day bustle - warm low bed -23 dB, rising softly as crane enters street 4..13.5s)
  const ambSrc = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'ambience', 'city', 'ambience_city_day_bustle.wav');
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-stream_loop', '-1', '-i', ambSrc,
    '-t', durStr,
    '-af', "highpass=f=120,lowpass=f=7000,volume='if(lt(t,4),0.04,if(lt(t,7),0.04+0.05*(t-4)/3,0.09))':eval=frame,afade=t=in:st=0:d=0.8,afade=t=out:st=12.6:d=0.9",
    '-ar', '48000', '-ac', '2', ambWav,
  ], { stdio: 'inherit' });

  // SFX stem (crane swoop & car passby neatly timed AFTER narrator line 1 ends at ~4.8s + sidewalk footsteps)
  const carSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'vehicles', 'vehicle_car_passby_doppler.wav');
  const whooshSfx = path.join(TPL_ROOT, 'audio', 'sfx-kit', 'whoosh-1.wav');
  const fs1 = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'footsteps', 'footstep_pavement_walk_01.wav');
  const fs2 = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'footsteps', 'footstep_pavement_walk_02.wav');
  const fs3 = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'footsteps', 'footstep_pavement_walk_03.wav');

  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-f', 'lavfi', '-i', `anullsrc=r=48000:cl=stereo:d=${durStr}`,
    '-i', whooshSfx,
    '-i', carSfx,
    '-i', fs1, '-i', fs2, '-i', fs3,
    '-filter_complex',
    `[1:a]volume=0.14,adelay=4550|4550[w1];` +
    `[2:a]volume=0.14,adelay=4800|4800[car];` +
    `[3:a]volume=0.22,adelay=5300|5300[f1];` +
    `[4:a]volume=0.20,adelay=5780|5780[f2];` +
    `[5:a]volume=0.22,adelay=6260|6260[f3];` +
    `[3:a]volume=0.20,adelay=6740|6740[f4];` +
    `[4:a]volume=0.18,adelay=7220|7220[f5];` +
    `[5:a]volume=0.16,adelay=7700|7700[f6];` +
    `[0:a][w1][car][f1][f2][f3][f4][f5][f6]amix=inputs=9:duration=first:normalize=0`,
    '-ar', '48000', '-ac', '2', sfxWav,
  ], { stdio: 'inherit' });

  // Combined voice-only stem (for mouth.mjs lip-sync analysis + clean dialogue ducking sidechain)
  const voxOnlyWav = path.join(previewDir, 'stem_voice_only.wav');
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-i', narWav, '-i', dlgWav,
    '-filter_complex', '[0:a][1:a]amix=inputs=2:duration=first:normalize=0',
    '-ar', '48000', '-ac', '2', voxOnlyWav,
  ], { stdio: 'inherit' });

  // Music stem (sunny lively marimba/pizzicato morning theme with smooth voice-ducking!)
  const musSrc = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'music', 'comedy', 'music_comedy_pizzicato_groove.wav');
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-i', musSrc,
    '-i', voxOnlyWav,
    '-t', durStr,
    '-filter_complex',
    `[0:a]atrim=0:${durStr},asetpts=PTS-STARTPTS,volume=0.22,afade=t=in:st=0:d=0.6,afade=t=out:st=12.4:d=1.1[m_raw];` +
    `[m_raw][1:a]sidechaincompress=threshold=0.015:ratio=5:attack=25:release=320:makeup=1`,
    '-ar', '48000', '-ac', '2', musWav,
  ], { stdio: 'inherit' });

  // Full 5-stem mix (preview_mix.wav)
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-i', narWav, '-i', dlgWav, '-i', musWav, '-i', ambWav, '-i', sfxWav,
    '-filter_complex', '[0:a][1:a][2:a][3:a][4:a]amix=inputs=5:duration=first:normalize=0,alimiter=limit=0.95',
    '-ar', '48000', '-ac', '2', mixWav,
  ], { stdio: 'inherit' });

  // Voice-only MP3 to template/voice/voice.mp3 so mouth.mjs computes pure speech lip-sync!
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', voxOnlyWav, '-b:a', '192k', path.join(TPL_ROOT, 'voice', 'voice.mp3')], { stdio: 'inherit' });
  console.log('Preview 5-stem mix built successfully at:', mixWav);
}

main().catch((e) => { console.error(e); process.exit(1); });
