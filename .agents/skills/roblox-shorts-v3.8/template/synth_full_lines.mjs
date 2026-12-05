import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const WORKSPACE_ROOT = 'E:\\Shubhang\\ANTIGRAVITY AI VIDEOS';
const REDESIGN_DIR = path.join(WORKSPACE_ROOT, 'Output', 'doc', 'zero_power_v38_redesign');
const AUDITIONS_DIR = path.join(REDESIGN_DIR, 'auditions');
const CLIPS_DIR = path.join(REDESIGN_DIR, 'dialogue_clips');
fs.mkdirSync(CLIPS_DIR, { recursive: true });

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
  throw new Error('ELEVENLABS_API_KEY missing in .env');
}

const VOICES = {
  narrator: 'iP95p4xoKVk53GoZ742B', // Chris
  eli: 'bIHbv24MWmeRgasZH58o',      // Will
  noah: 'IKne3meq5aSn9XLyUdCD',     // Charlie
  victor: 'SOYHLrjzK2X1ezoPC6cr',   // Harry
  professor: 'pqHfZKP75CvOlQylNhV4',// Bill
  father: 'JBFqnCBsd6RMkjVDRZzb',   // George
  whisper: 'N2lVS1w4EtoT3dr4eOWO',  // Callum
};

const LINES_TO_SYNTH = [
  {
    id: 'beat04_professor',
    speaker: 'professor',
    text: 'Welcome, teens! Step onto the scanner and claim your destiny!',
    settings: { stability: 0.5, similarity_boost: 0.8, style: 0.25, use_speaker_boost: true, speed: 1.07 },
  },
  {
    id: 'beat06_narrator',
    speaker: 'narrator',
    text: 'Every kid got lightning, shields, or fire. Then came Eli.',
    settings: { stability: 0.5, similarity_boost: 0.78, style: 0.2, use_speaker_boost: true, speed: 1.07 },
  },
  {
    id: 'beat08_victor',
    speaker: 'victor',
    text: '[laughs] Zero power! Not even good enough to carry my bags!',
    settings: { stability: 0.0, similarity_boost: 0.76, style: 0.35, use_speaker_boost: true, speed: 1.08 },
  },
  {
    id: 'beat09_narrator',
    speaker: 'narrator',
    text: 'The whole town laughed him out. Even his best friend went quiet.',
    settings: { stability: 0.5, similarity_boost: 0.78, style: 0.15, use_speaker_boost: true, speed: 1.05 },
  },
  {
    id: 'beat10_whisper',
    speaker: 'whisper',
    text: "[whispers] It's not a zero, Eli... turn your hand sideways.",
    settings: { stability: 0.0, similarity_boost: 0.76, style: 0.25, use_speaker_boost: true, speed: 1.00 },
  },
  {
    id: 'beat11_narrator',
    speaker: 'narrator',
    text: 'When Eli tilted his wrist, that flat circle locked sideways... into Infinity.',
    settings: { stability: 0.5, similarity_boost: 0.78, style: 0.25, use_speaker_boost: true, speed: 1.06 },
  },
  {
    id: 'beat12_father',
    speaker: 'father',
    text: "Alert on console seven?! That zero shouldn't even exist.",
    settings: { stability: 0.5, similarity_boost: 0.8, style: 0.25, use_speaker_boost: true, speed: 1.05 },
  },
  {
    id: 'beat13_father',
    speaker: 'father',
    text: 'Find the boy tonight. Lock him away before he wakes it up!',
    settings: { stability: 0.5, similarity_boost: 0.8, style: 0.25, use_speaker_boost: true, speed: 1.07 },
  },
  {
    id: 'beat14_narrator',
    speaker: 'narrator',
    text: "His power wasn't empty. They were terrified of it. Part two?",
    settings: { stability: 0.5, similarity_boost: 0.78, style: 0.25, use_speaker_boost: true, speed: 1.06 },
  },
];

function probeDuration(filePath) {
  return parseFloat(
    execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', filePath], { encoding: 'utf8' }).trim()
  );
}

async function synthLine(item, apiKey) {
  const mp3Path = path.join(CLIPS_DIR, `${item.id}.mp3`);
  const alignPath = path.join(CLIPS_DIR, `${item.id}_align.json`);
  if (fs.existsSync(mp3Path) && fs.existsSync(alignPath)) {
    return { ...item, mp3Path, cached: true, ...JSON.parse(fs.readFileSync(alignPath, 'utf8')) };
  }
  const res = await fetch(
    `https://api.elevenlabs.io/v1/text-to-speech/${VOICES[item.speaker]}/with-timestamps?output_format=mp3_44100_128`,
    {
      method: 'POST',
      headers: { 'xi-api-key': apiKey, 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: item.text, model_id: 'eleven_v3', voice_settings: item.settings }),
    }
  );
  if (!res.ok) throw new Error(`${item.id} failed (${res.status}): ${await res.text()}`);
  const data = await res.json();
  fs.writeFileSync(mp3Path, Buffer.from(data.audio_base64, 'base64'));
  fs.writeFileSync(alignPath, JSON.stringify({ text: item.text, alignment: data.alignment }, null, 2));
  return { ...item, mp3Path, cached: false, alignment: data.alignment };
}

async function main() {
  const apiKey = loadElevenLabsKey();
  let newChars = 0;

  const existing = [
    { id: 'beat01_narrator', speaker: 'narrator', mp3Path: path.join(AUDITIONS_DIR, 'narrator_02_chris_v3.mp3'), text: 'In this town, the number on your hand decides your whole life.' },
    { id: 'beat02_eli', speaker: 'eli', mp3Path: path.join(AUDITIONS_DIR, 'char_eli_open_v3.mp3'), text: "Today's my sixteenth birthday! I can't wait!" },
    { id: 'beat03_noah', speaker: 'noah', mp3Path: path.join(AUDITIONS_DIR, 'char_noah_charlie_v3.mp3'), text: "Bro, last year you couldn't even open a pickle jar!" },
    { id: 'beat05_victor', speaker: 'victor', mp3Path: path.join(AUDITIONS_DIR, 'char_victor_harry_v3.mp3'), text: "Nine-nine-nine! Face it, Eli—you're basically an NPC!" },
    { id: 'beat07_eli', speaker: 'eli', mp3Path: path.join(AUDITIONS_DIR, 'char_eli_will_v3.mp3'), text: "Wait, zero?! No way... why isn't my hand glowing?!" },
  ];

  const all = {};
  for (const e of existing) {
    all[e.id] = { ...e, dur: probeDuration(e.mp3Path), reused: true };
  }

  for (const item of LINES_TO_SYNTH) {
    const r = await synthLine(item, apiKey);
    if (!r.cached) newChars += item.text.length;
    const ends = r.alignment?.character_end_times_seconds || [];
    const speechEnd = ends.length ? ends[ends.length - 1] : probeDuration(r.mp3Path);
    all[item.id] = {
      ...item,
      mp3Path: r.mp3Path,
      dur: probeDuration(r.mp3Path),
      speechEnd,
      reused: false,
      cached: r.cached,
    };
  }

  const ordered = [
    'beat01_narrator', 'beat02_eli', 'beat03_noah', 'beat04_professor',
    'beat05_victor', 'beat06_narrator', 'beat07_eli', 'beat08_victor',
    'beat09_narrator', 'beat10_whisper', 'beat11_narrator', 'beat12_father',
    'beat13_father', 'beat14_narrator',
  ];

  let totalSpeech = 0;
  console.log('=== 14-BEAT INVENTORY ===');
  for (const id of ordered) {
    const x = all[id];
    const active = x.speechEnd ? Math.min(x.dur, x.speechEnd + 0.08) : x.dur;
    totalSpeech += active;
    console.log(`${id.padEnd(18)} | ${x.speaker.padEnd(9)} | raw=${x.dur.toFixed(2)}s | speechEnd=${(x.speechEnd ?? x.dur).toFixed(2)}s | reused=${x.reused}`);
  }
  console.log(`New ElevenLabs chars used: ${newChars} | Sum active speech across all 14 beats: ${totalSpeech.toFixed(2)}s`);
  fs.writeFileSync(path.join(CLIPS_DIR, 'inventory.json'), JSON.stringify(all, null, 2));
}

main().catch((e) => { console.error(e.message); process.exit(1); });

