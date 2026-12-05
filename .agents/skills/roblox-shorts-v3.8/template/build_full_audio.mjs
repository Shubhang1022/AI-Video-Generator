import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const WORKSPACE_ROOT = 'E:\\Shubhang\\ANTIGRAVITY AI VIDEOS';
const TPL_ROOT = path.join(WORKSPACE_ROOT, '.agents', 'skills', 'roblox-shorts-v3.8', 'template');
const REDESIGN_DIR = path.join(WORKSPACE_ROOT, 'Output', 'doc', 'zero_power_v38_redesign');
const AUDITIONS_DIR = path.join(REDESIGN_DIR, 'auditions');
const CLIPS_DIR = path.join(REDESIGN_DIR, 'dialogue_clips');
const PREVIEW_STEMS = path.join(REDESIGN_DIR, 'preview_stems');
const FULL_STEMS = path.join(REDESIGN_DIR, 'full_stems');
fs.mkdirSync(FULL_STEMS, { recursive: true });

function probeDuration(filePath) {
  return parseFloat(
    execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', filePath], { encoding: 'utf8' }).trim()
  );
}

// Extract clean word timings proportional to character length or from ElevenLabs _align.json if simple single segment
function alignToWords(alignment, displayText, maxDur, remapFn = null) {
  const chars = alignment?.characters || [];
  const starts = alignment?.character_start_times_seconds || [];
  const ends = alignment?.character_end_times_seconds || [];
  if (!chars.length) return null;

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
      if (cur) {
        words.push({ word: cur, start: wStart, end: wEnd });
        cur = '';
        wStart = null;
      }
    } else {
      if (wStart === null) wStart = starts[i] ?? 0;
      wEnd = ends[i] ?? wStart;
      cur += ch;
    }
  }
  if (cur) words.push({ word: cur, start: wStart, end: wEnd });

  return words.map((w) => {
    const s = remapFn ? remapFn(w.start) : w.start;
    const e = remapFn ? remapFn(w.end) : w.end;
    return {
      word: w.word,
      start: +Math.max(0, Math.min(maxDur - 0.04, s)).toFixed(3),
      end: +Math.max(0, Math.min(maxDur, e)).toFixed(3),
    };
  });
}

function proportionalWords(displayText, dur, lead = 0.04) {
  const tokens = displayText.split(/\s+/).filter(Boolean);
  const weights = tokens.map((w) => Math.max(2, w.replace(/[^a-zA-Z0-9]/g, '').length));
  const total = weights.reduce((a, b) => a + b, 0);
  const speakDur = Math.max(0.4, dur - lead - 0.06);
  let cur = lead;
  return tokens.map((word, idx) => {
    const wDur = (weights[idx] / total) * speakDur;
    const item = { word, start: +cur.toFixed(3), end: +(cur + wDur).toFixed(3) };
    cur += wDur;
    return item;
  });
}

// Join multiple segments of a source MP3 with clean 15ms crossfades to tighten ONLY dead pauses (never stretch voices!)
function sliceAndJoin(srcMp3, outWav, segments, gapDur = 0.24, tempo = 1.0) {
  // Decode whole src to temp 48k stereo wav once for sample-accurate cuts
  const rawWav = outWav.replace(/\.wav$/, '_raw.wav');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', srcMp3, '-ar', '48000', '-ac', '2', rawWav], { stdio: 'inherit' });
  const totalRaw = probeDuration(rawWav);

  if (segments.length === 1) {
    const [a, b0] = segments[0];
    const b = Math.min(totalRaw, b0 ?? totalRaw);
    const keep = Math.max(0.3, b - a);
    const af = [
      'highpass=f=80',
      tempo !== 1.0 ? `atempo=${tempo}` : null,
      `afade=t=in:st=0:d=0.015`,
      `afade=t=out:st=${Math.max(0, keep / tempo - 0.05).toFixed(3)}:d=0.05`,
      'loudnorm=I=-16:TP=-1.5:LRA=9',
    ].filter(Boolean).join(',');
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-ss', a.toFixed(3), '-t', keep.toFixed(3), '-i', rawWav, '-af', af, '-ar', '48000', '-ac', '2', outWav], { stdio: 'inherit' });
    fs.unlinkSync(rawWav);
    return (tOrig) => Math.max(0, (tOrig - a) / tempo);
  }

  // Multiple segments separated by shortened dead pauses
  const parts = [];
  const maps = [];
  let outCursor = 0;
  for (let i = 0; i < segments.length; i++) {
    const [a, b0] = segments[i];
    const b = Math.min(totalRaw, b0 ?? totalRaw);
    const segLen = Math.max(0.1, b - a);
    const partWav = outWav.replace(/\.wav$/, `_p${i}.wav`);
    execFileSync('ffmpeg', [
      '-y', '-loglevel', 'error',
      '-ss', a.toFixed(3), '-t', segLen.toFixed(3), '-i', rawWav,
      '-af', `afade=t=in:st=0:d=0.015,afade=t=out:st=${Math.max(0, segLen - 0.025).toFixed(3)}:d=0.025`,
      '-ar', '48000', '-ac', '2', partWav,
    ], { stdio: 'inherit' });
    parts.push(partWav);
    maps.push({ inStart: a, inEnd: b, outStart: outCursor, outLen: segLen });
    outCursor += segLen;
    if (i < segments.length - 1) {
      const g = Array.isArray(gapDur) ? gapDur[i] : gapDur;
      if (g > 0.01) {
        const silWav = outWav.replace(/\.wav$/, `_g${i}.wav`);
        execFileSync('ffmpeg', [
          '-y', '-loglevel', 'error',
          '-f', 'lavfi', '-i', `anullsrc=r=48000:cl=stereo:d=${g.toFixed(3)}`,
          '-ar', '48000', '-ac', '2', silWav,
        ], { stdio: 'inherit' });
        parts.push(silWav);
        outCursor += g;
      }
    }
  }

  const listTxt = outWav.replace(/\.wav$/, '_list.txt');
  fs.writeFileSync(listTxt, parts.map((p) => `file '${p.replace(/'/g, "'\\''")}'`).join('\n'));
  const preNorm = outWav.replace(/\.wav$/, '_pre.wav');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', listTxt, '-c:a', 'pcm_s16le', preNorm], { stdio: 'inherit' });
  const af = [
    'highpass=f=80',
    tempo !== 1.0 ? `atempo=${tempo}` : null,
    'loudnorm=I=-16:TP=-1.5:LRA=9',
  ].filter(Boolean).join(',');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', preNorm, '-af', af, '-ar', '48000', '-ac', '2', outWav], { stdio: 'inherit' });

  for (const p of parts) fs.unlinkSync(p);
  fs.unlinkSync(listTxt);
  fs.unlinkSync(preNorm);
  fs.unlinkSync(rawWav);

  return (tOrig) => {
    for (const m of maps) {
      if (tOrig <= m.inEnd + 0.08) {
        const clp = Math.max(m.inStart, Math.min(m.inEnd, tOrig));
        return (m.outStart + (clp - m.inStart)) / tempo;
      }
    }
    return outCursor / tempo;
  };
}

function readAlign(dir, name) {
  const p = path.join(dir, name);
  return fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, 'utf8')).alignment : null;
}

async function main() {
  // Exact 14-beat specification preserving 00:00–00:13.50 bit-for-bit!
  const beatsSpec = [
    // Beat 1..3: EXACT approved preview stems (zero re-synthesis or timing shift!)
    {
      id: 'beat01_narrator', speaker: 'narrator', start: 1.55,
      useExistingWav: path.join(PREVIEW_STEMS, 'line1_narrator.wav'),
      display: 'In this town, the number on your hand decides your whole life.',
      align: null, customWords: null, // preserve proportional from preview
    },
    {
      id: 'beat02_eli', speaker: 'eli', start: 5.55,
      useExistingWav: path.join(PREVIEW_STEMS, 'line2_eli.wav'),
      display: "Today's my sixteenth birthday! I can't wait!",
      customWords: [
        { word: "Today's", start: 0.00, end: 0.48 },
        { word: 'my', start: 0.533, end: 0.64 },
        { word: 'sixteenth', start: 0.74, end: 1.28 },
        { word: 'birthday!', start: 1.351, end: 2.37 },
        { word: 'I', start: 2.37, end: 2.56 },
        { word: "can't", start: 2.62, end: 2.88 },
        { word: 'wait!', start: 2.96, end: 3.35 },
      ],
    },
    {
      id: 'beat03_noah', speaker: 'noah', start: 9.45,
      useExistingWav: path.join(PREVIEW_STEMS, 'line3_noah.wav'),
      display: "Bro, last year you couldn't even open a pickle jar!",
      speechLead: 0.65,
    },

    // Beat 4..14: Act 2 Ceremony -> Act 3 Zero -> Act 4 Infinity -> Act 5 Vault & Climax (all 1.00x–1.08x natural cadence)
    {
      id: 'beat04_professor', speaker: 'professor', start: 13.90,
      src: path.join(CLIPS_DIR, 'beat04_professor.mp3'),
      display: 'Welcome, teens! Step onto the scanner and claim your destiny!',
      segments: [[0.0, 1.42], [1.68, 4.52]], gaps: [0.20], tempo: 1.05,
      align: readAlign(CLIPS_DIR, 'beat04_professor_align.json'),
    },
    {
      id: 'beat05_victor', speaker: 'victor', start: 18.55,
      src: path.join(AUDITIONS_DIR, 'char_victor_harry_v3.mp3'),
      display: "Nine-nine-nine! Face it, Eli—you're basically an NPC!",
      segments: [[0.0, 1.12], [1.75, 4.68]], gaps: [0.22], tempo: 1.05,
    },
    {
      id: 'beat06_narrator', speaker: 'narrator', start: 22.85,
      src: path.join(CLIPS_DIR, 'beat06_narrator.mp3'),
      display: 'Every kid got lightning, shields, or fire. Then came Eli.',
      segments: [[0.08, 2.22], [2.62, 4.24]], gaps: [0.22], tempo: 1.05,
      align: readAlign(CLIPS_DIR, 'beat06_narrator_align.json'),
    },
    {
      id: 'beat07_eli', speaker: 'eli', start: 27.55,
      src: path.join(AUDITIONS_DIR, 'char_eli_will_v3.mp3'),
      display: "Wait, zero?! No way... why isn't my hand glowing?!",
      segments: [[0.0, 0.45], [0.92, 1.62], [2.34, 3.45], [4.05, 5.44]],
      gaps: [0.22, 0.28, 0.22], tempo: 1.05,
    },
    {
      id: 'beat08_victor', speaker: 'victor', start: 32.00,
      src: path.join(CLIPS_DIR, 'beat08_victor.mp3'),
      display: '[laughs] Zero power! Not even good enough to carry my bags!',
      displayClean: 'Zero power! Not even good enough to carry my bags!',
      segments: [[0.08, 4.30]], gaps: [], tempo: 1.05,
      align: readAlign(CLIPS_DIR, 'beat08_victor_align.json'),
      speechLead: 0.52,
    },
    {
      id: 'beat09_narrator', speaker: 'narrator', start: 36.35,
      src: path.join(CLIPS_DIR, 'beat09_narrator.mp3'),
      display: 'The whole town laughed him out. Even his best friend went quiet.',
      segments: [[0.0, 1.50], [2.00, 3.36]], gaps: [0.22], tempo: 1.04,
      align: readAlign(CLIPS_DIR, 'beat09_narrator_align.json'),
    },
    {
      id: 'beat10_whisper', speaker: 'whisper', start: 39.85,
      src: path.join(CLIPS_DIR, 'beat10_whisper.mp3'),
      display: "It's not a zero, Eli... turn your hand sideways.",
      segments: [[0.10, 2.12], [2.40, 4.24]], gaps: [0.24], tempo: 1.02,
      align: readAlign(CLIPS_DIR, 'beat10_whisper_align.json'),
    },
    {
      id: 'beat11_narrator', speaker: 'narrator', start: 44.15,
      src: path.join(CLIPS_DIR, 'beat11_narrator.mp3'),
      display: 'When Eli tilted his wrist, that flat circle locked sideways... into Infinity.',
      segments: [[0.10, 4.02], [5.18, 6.24]], gaps: [0.36], tempo: 1.06,
      align: readAlign(CLIPS_DIR, 'beat11_narrator_align.json'),
    },
    {
      id: 'beat12_father', speaker: 'father', start: 49.65,
      src: path.join(CLIPS_DIR, 'beat12_father.mp3'),
      display: "Alert on console seven?! That zero shouldn't even exist.",
      segments: [[0.0, 1.76], [2.40, 4.24]], gaps: [0.22], tempo: 1.05,
      align: readAlign(CLIPS_DIR, 'beat12_father_align.json'),
    },
    {
      id: 'beat13_father', speaker: 'father', start: 53.55,
      src: path.join(CLIPS_DIR, 'beat13_father.mp3'),
      display: 'Find the boy tonight. Lock him away before he wakes it up!',
      segments: [[0.0, 1.18], [1.80, 3.60]], gaps: [0.20], tempo: 1.06,
      align: readAlign(CLIPS_DIR, 'beat13_father_align.json'),
    },
    {
      id: 'beat14_narrator', speaker: 'narrator', start: 56.78,
      src: path.join(CLIPS_DIR, 'beat14_narrator.mp3'),
      display: "His power wasn't empty. They were terrified of it. Part two?",
      segments: [[0.0, 2.75], [3.10, 3.60]], gaps: [0.18], tempo: 1.08,
      align: readAlign(CLIPS_DIR, 'beat14_narrator_align.json'),
    },
  ];

  const lines = [];
  const narInputs = [];
  const dlgInputs = [];

  for (const b of beatsSpec) {
    const wavOut = path.join(FULL_STEMS, `${b.id}.wav`);
    let remapFn = null;
    if (b.useExistingWav) {
      fs.copyFileSync(b.useExistingWav, wavOut);
    } else {
      remapFn = sliceAndJoin(b.src, wavOut, b.segments, b.gaps, b.tempo);
    }
    const dur = probeDuration(wavOut);
    const captionText = b.displayClean || b.display;

    let relWords;
    if (b.customWords) {
      relWords = b.customWords;
    } else if (b.align && remapFn) {
      relWords = alignToWords(b.align, captionText, dur, remapFn);
    } else if (b.speechLead) {
      const talkDur = Math.max(0.4, dur - b.speechLead);
      relWords = proportionalWords(captionText, talkDur, 0.04).map((w) => ({
        word: w.word,
        start: +(w.start + b.speechLead).toFixed(3),
        end: +(Math.min(dur, w.end + b.speechLead)).toFixed(3),
      }));
    } else {
      relWords = proportionalWords(captionText, dur, 0.04);
    }

    const absWords = relWords.map((w) => ({
      word: w.word,
      start: +(b.start + w.start).toFixed(3),
      end: +(b.start + Math.min(dur, w.end)).toFixed(3),
    }));

    const end = +(b.start + dur).toFixed(3);
    lines.push({
      id: b.id,
      speaker: b.speaker,
      text: captionText,
      start: +b.start.toFixed(3),
      end,
      words: absWords,
    });

    if (b.speaker === 'narrator') narInputs.push({ wav: wavOut, start: b.start });
    else dlgInputs.push({ wav: wavOut, start: b.start });

    console.log(`${b.id.padEnd(18)} | ${b.speaker.padEnd(9)} | ${b.start.toFixed(2)}s -> ${end.toFixed(2)}s (${dur.toFixed(2)}s)`);
  }

  // Verify ZERO overlap between adjacent lines!
  for (let i = 1; i < lines.length; i++) {
    const gap = lines[i].start - lines[i - 1].end;
    if (gap < 0.04) {
      throw new Error(`Line collision between ${lines[i - 1].id} (ends ${lines[i - 1].end}) and ${lines[i].id} (starts ${lines[i].start})`);
    }
  }

  // Write timing.json + subtitles.srt
  const timing = { fps: 30, duration: 60.0, lines };
  fs.writeFileSync(path.join(TPL_ROOT, 'voice', 'timing.json'), JSON.stringify(timing, null, 2));

  const srt = lines.map((l, i) => {
    const fmt = (s) => {
      const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = Math.floor(s % 60), ms = Math.round((s % 1) * 1000);
      return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')},${String(ms).padStart(3, '0')}`;
    };
    return `${i + 1}\n${fmt(l.start)} --> ${fmt(l.end)}\n${l.text}\n`;
  }).join('\n');
  fs.writeFileSync(path.join(REDESIGN_DIR, 'subtitles_60s.srt'), srt);
  fs.writeFileSync(path.join(TPL_ROOT, 'voice', 'subtitles.srt'), srt);

  const DUR = '60.000';
  const narWav = path.join(FULL_STEMS, 'stem_narration.wav');
  const dlgWav = path.join(FULL_STEMS, 'stem_dialogue.wav');
  const voxOnlyWav = path.join(FULL_STEMS, 'stem_voice_only.wav');
  const ambWav = path.join(FULL_STEMS, 'stem_ambience.wav');
  const musWav = path.join(FULL_STEMS, 'stem_music.wav');
  const sfxWav = path.join(FULL_STEMS, 'stem_sfx.wav');
  const mixWav = path.join(FULL_STEMS, 'full_mix_60s.wav');

  const mixInputs = (items, outPath) => {
    const args = ['-y', '-loglevel', 'error', '-f', 'lavfi', '-i', `anullsrc=r=48000:cl=stereo:d=${DUR}`];
    const chains = [];
    const labels = ['[0:a]'];
    items.forEach((it, idx) => {
      args.push('-i', it.wav);
      const ms = Math.round(it.start * 1000);
      chains.push(`[${idx + 1}:a]adelay=${ms}|${ms}[s${idx}]`);
      labels.push(`[s${idx}]`);
    });
    const fc = `${chains.join(';')};${labels.join('')}amix=inputs=${items.length + 1}:duration=first:normalize=0`;
    args.push('-filter_complex', fc, '-ar', '48000', '-ac', '2', outPath);
    execFileSync('ffmpeg', args, { stdio: 'inherit' });
  };

  mixInputs(narInputs, narWav);
  mixInputs(dlgInputs, dlgWav);

  // Voice-only master for mouth.mjs + music sidechain compression
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-i', narWav, '-i', dlgWav,
    '-filter_complex', '[0:a][1:a]amix=inputs=2:duration=first:normalize=0',
    '-ar', '48000', '-ac', '2', voxOnlyWav,
  ], { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', voxOnlyWav, '-b:a', '192k', path.join(TPL_ROOT, 'voice', 'voice.mp3')], { stdio: 'inherit' });

  // ── 3. Ambience Stem (Scene-aware: Sunny City Day 0..36.2s -> Quiet Indoor Bedroom/Vault 36.0..60s) ──
  const ambCity = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'ambience', 'city', 'ambience_city_day_bustle.wav');
  const ambRoom = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'ambience', 'indoor', 'ambience_indoor_room_tone.wav');
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-stream_loop', '-1', '-i', ambCity,
    '-stream_loop', '-1', '-i', ambRoom,
    '-filter_complex',
    `[0:a]atrim=0:37.2,asetpts=PTS-STARTPTS,highpass=f=120,lowpass=f=7000,` +
    `volume='if(lt(t,4),0.04,if(lt(t,7),0.04+0.05*(t-4)/3,if(lt(t,27.2),0.085,if(lt(t,35.8),0.06,0.02))))':eval=frame,` +
    `afade=t=in:st=0:d=0.8,afade=t=out:st=35.8:d=1.4[a_out];` +
    `[1:a]atrim=0:24.8,asetpts=PTS-STARTPTS,highpass=f=90,volume=0.05,afade=t=in:st=0:d=1.2,afade=t=out:st=23.2:d=1.5,adelay=35400|35400[a_in];` +
    `[a_out][a_in]amix=inputs=2:duration=longest:normalize=0,atrim=0:${DUR}`,
    '-ar', '48000', '-ac', '2', ambWav,
  ], { stdio: 'inherit' });

  // ── 4. Music Stem (Multi-cue emotional arc + cold stop on ZERO + sidechain ducking!) ──
  const mMorning = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'music', 'comedy', 'music_comedy_pizzicato_groove.wav');
  const mHero = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'music', 'adventure', 'music_adventure_heroic_stride.wav');
  const mBrass = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'music', 'transitions', 'music_transition_pursuit_brass_stabs.wav');
  const mPiano = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'music', 'emotional', 'music_emotional_warm_piano_reflection.wav');
  const mMystery = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'music', 'mystery', 'music_mystery_tiptoe_curious.wav');
  const mPulse = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'music', 'transitions', 'music_tension_pulse_beat.wav');
  const mRiser = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'music', 'transitions', 'suspense_tension_riser.wav');

  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-f', 'lavfi', '-i', `anullsrc=r=48000:cl=stereo:d=${DUR}`,
    '-i', mMorning,
    '-stream_loop', '-1', '-i', mHero,
    '-i', mBrass,
    '-i', mPiano,
    '-i', mMystery,
    '-stream_loop', '-1', '-i', mPulse,
    '-i', mRiser,
    '-i', voxOnlyWav,
    '-filter_complex',
    // Cue 1 (0..14.4s): Morning bouncy marimba (matches preview cleanly)
    `[1:a]atrim=0:14.4,asetpts=PTS-STARTPTS,volume=0.22,afade=t=in:st=0:d=0.6,afade=t=out:st=13.3:d=1.1[m1];` +
    // Cue 2 (13.3..26.8s): Heroic Ceremony Stride (cuts dead cleanly at 26.7s right before ZERO error!)
    `[2:a]atrim=0:13.5,asetpts=PTS-STARTPTS,volume=0.20,afade=t=in:st=0:d=0.9,afade=t=out:st=13.2:d=0.15,adelay=13300|13300[m2];` +
    // Accent (18.1..21.2s): Victor 999 stabs swell
    `[3:a]atrim=0:3.2,asetpts=PTS-STARTPTS,volume=0.16,afade=t=in:st=0:d=0.2,afade=t=out:st=2.2:d=1.0,adelay=18100|18100[m2b];` +
    // COLD SILENCE GAP at 26.7..29.6s (Zero humiliation drop!)
    // Cue 3 (29.6..40.0s): Warm reflective piano (Eli humiliation & quiet loneliness)
    `[4:a]atrim=0:10.4,asetpts=PTS-STARTPTS,volume=0.24,afade=t=in:st=0:d=1.0,afade=t=out:st=9.2:d=1.2,adelay=29600|29600[m3];` +
    // Cue 4 (39.3..49.6s): Curious mystery tiptoe (Whisper & 0->Infinity rotation)
    `[5:a]atrim=0:10.3,asetpts=PTS-STARTPTS,volume=0.21,afade=t=in:st=0:d=0.9,afade=t=out:st=9.2:d=1.1,adelay=39300|39300[m4];` +
    // Cue 5 (49.1..60.0s): Tension Pulse + Suspense Riser peaking into Vault & Golden Eyes cliffhanger
    `[6:a]atrim=0:10.9,asetpts=PTS-STARTPTS,volume=0.24,afade=t=in:st=0:d=0.6,afade=t=out:st=10.3:d=0.6,adelay=49100|49100[m5];` +
    `[7:a]atrim=0:10.0,asetpts=PTS-STARTPTS,volume=0.24,afade=t=in:st=0:d=1.5,afade=t=out:st=9.6:d=0.4,adelay=49700|49700[m5r];` +
    `[0:a][m1][m2][m2b][m3][m4][m5][m5r]amix=inputs=8:duration=first:normalize=0[mus_raw];` +
    `[mus_raw][8:a]sidechaincompress=threshold=0.015:ratio=5:attack=25:release=320:makeup=1`,
    '-ar', '48000', '-ac', '2', musWav,
  ], { stdio: 'inherit' });

  // ── 5. SFX Stem (Frame-locked foley & story beats across 0..60s) ──
  const carSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'vehicles', 'vehicle_car_passby_doppler.wav');
  const whooshSfx = path.join(TPL_ROOT, 'audio', 'sfx-kit', 'whoosh-1.wav');
  const fs1 = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'footsteps', 'footstep_pavement_walk_01.wav');
  const fs2 = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'footsteps', 'footstep_pavement_walk_02.wav');
  const fs3 = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'footsteps', 'footstep_pavement_walk_03.wav');
  const chimeSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'ui', 'chime_positive_bell.wav');
  const errSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'ui', 'ui_error_alert.wav');
  const recStopSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'comedy', 'comedy_record_stop.wav');
  const gaspSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'reactions', 'reaction_gasp_shock.wav');
  const sparkleSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'adventure', 'magic_adventure_sparkle.wav');
  const impactSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'suspense', 'dramatic_cinematic_impact.wav');
  const subHitSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'suspense', 'deep_sub_bass_hit.wav');
  const subDropSfx = path.join(WORKSPACE_ROOT, 'assets', 'audio', 'sfx', 'suspense', 'suspense_sub_drop_drone.wav');

  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-f', 'lavfi', '-i', `anullsrc=r=48000:cl=stereo:d=${DUR}`,
    '-i', whooshSfx,   // 1
    '-i', carSfx,      // 2
    '-i', fs1, '-i', fs2, '-i', fs3, // 3,4,5
    '-i', chimeSfx,    // 6
    '-i', errSfx,      // 7
    '-i', recStopSfx,  // 8
    '-i', gaspSfx,     // 9
    '-i', sparkleSfx,  // 10
    '-i', impactSfx,   // 11
    '-i', subHitSfx,   // 12
    '-i', subDropSfx,  // 13
    '-filter_complex',
    // Act 1 opening (identical to preview)
    `[1:a]volume=0.14,adelay=4550|4550[w1];` +
    `[2:a]volume=0.14,adelay=4800|4800[car];` +
    `[3:a]volume=0.22,adelay=5300|5300[f1];` +
    `[4:a]volume=0.20,adelay=5780|5780[f2];` +
    `[5:a]volume=0.22,adelay=6260|6260[f3];` +
    `[3:a]volume=0.20,adelay=6740|6740[f4];` +
    `[4:a]volume=0.18,adelay=7220|7220[f5];` +
    `[5:a]volume=0.16,adelay=7700|7700[f6];` +
    // Act 2 ceremony transition & Victor 999 flame ignite + classmates power showcase
    `[1:a]volume=0.18,adelay=13250|13250[w2];` +
    `[6:a]volume=0.22,adelay=17950|17950[chime1];` +
    `[11:a]volume=0.24,adelay=18500|18500[vic_boom];` +
    `[10:a]volume=0.20,adelay=23100|23100[kids_spk];` +
    // Act 3 Eli ZERO readout fail + music stop + crowd gasp
    `[8:a]volume=0.26,adelay=26720|26720[stop];` +
    `[7:a]volume=0.25,adelay=26800|26800[err];` +
    `[9:a]volume=0.28,adelay=27200|27200[gasp];` +
    // Act 4 Whisper -> 0 rotates into Infinity sparkle + deep sub hit
    `[10:a]volume=0.24,adelay=43900|43900[inf_spk];` +
    `[12:a]volume=0.26,adelay=47950|47950[inf_hit];` +
    // Act 5 Vault alarm smash + final golden-eyes black cliffhanger drop
    `[11:a]volume=0.28,adelay=49300|49300[v_boom];` +
    `[13:a]volume=0.34,adelay=59200|59200[end_drop];` +
    `[0:a][w1][car][f1][f2][f3][f4][f5][f6][w2][chime1][vic_boom][kids_spk][stop][err][gasp][inf_spk][inf_hit][v_boom][end_drop]amix=inputs=20:duration=first:normalize=0`,
    '-ar', '48000', '-ac', '2', sfxWav,
  ], { stdio: 'inherit' });

  // ── Combine ALL 5 Separate Stems into Cinema Master ──
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-i', narWav, '-i', dlgWav, '-i', musWav, '-i', ambWav, '-i', sfxWav,
    '-filter_complex', '[0:a][1:a][2:a][3:a][4:a]amix=inputs=5:duration=first:normalize=0,alimiter=limit=0.95',
    '-ar', '48000', '-ac', '2', mixWav,
  ], { stdio: 'inherit' });

  console.log('ALL 5 FULL 60s STEMS + FULL MASTER BUILT AT:', mixWav);
}

main().catch((e) => { console.error(e); process.exit(1); });
