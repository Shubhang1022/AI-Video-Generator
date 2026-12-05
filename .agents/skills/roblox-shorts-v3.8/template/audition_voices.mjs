import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const WORKSPACE_ROOT = 'E:\\Shubhang\\ANTIGRAVITY AI VIDEOS';
const OUT_DIR = path.join(WORKSPACE_ROOT, 'Output', 'doc', 'zero_power_v38_redesign', 'auditions');
fs.mkdirSync(OUT_DIR, { recursive: true });

function loadElevenLabsKey() {
  const envPath = path.join(WORKSPACE_ROOT, '.env');
  const raw = fs.readFileSync(envPath, 'utf8');
  for (const line of raw.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#')) continue;
    const eq = trimmed.indexOf('=');
    if (eq === -1) continue;
    const k = trimmed.slice(0, eq).trim();
    const v = trimmed.slice(eq + 1).trim().replace(/^['"]|['"]$/g, '');
    if (k === 'ELEVENLABS_API_KEY') return v;
  }
  throw new Error('ELEVENLABS_API_KEY missing in .env');
}

const API_KEY = loadElevenLabsKey();

const NARRATOR_TEXT = 'In this town, the number on your hand decides your whole life.';

const AUDITIONS = [
  // Narrator candidates across ElevenLabs v3 & Multilingual v2
  {
    id: 'narrator_01_brian_v3',
    role: 'Narrator (Brian / eleven_v3)',
    voiceId: 'nPczCjzI2devNBz1zQrb',
    modelId: 'eleven_v3',
    text: NARRATOR_TEXT,
    voiceSettings: { stability: 0.5, similarity_boost: 0.78, style: 0.15, use_speaker_boost: true, speed: 1.04 },
  },
  {
    id: 'narrator_02_chris_v3',
    role: 'Narrator (Chris / eleven_v3)',
    voiceId: 'iP95p4xoKVk53GoZ742B',
    modelId: 'eleven_v3',
    text: NARRATOR_TEXT,
    voiceSettings: { stability: 0.5, similarity_boost: 0.78, style: 0.2, use_speaker_boost: true, speed: 1.05 },
  },
  {
    id: 'narrator_03_adam_mv2',
    role: 'Narrator (Adam / eleven_multilingual_v2)',
    voiceId: 'pNInz6obpgDQGcFmaJgB',
    modelId: 'eleven_multilingual_v2',
    text: NARRATOR_TEXT,
    voiceSettings: { stability: 0.45, similarity_boost: 0.78, style: 0.25, use_speaker_boost: true, speed: 1.06 },
  },
  {
    id: 'narrator_04_daniel_v3',
    role: 'Narrator (Daniel / eleven_v3)',
    voiceId: 'onwK4e9ZLuTAKqWW03F9',
    modelId: 'eleven_v3',
    text: NARRATOR_TEXT,
    voiceSettings: { stability: 0.5, similarity_boost: 0.78, style: 0.2, use_speaker_boost: true, speed: 1.02 },
  },

  // Character voice candidates (distinct vocal identities & acting)
  {
    id: 'char_eli_will_v3',
    role: 'Eli (Will / eleven_v3)',
    voiceId: 'bIHbv24MWmeRgasZH58o',
    modelId: 'eleven_v3',
    text: "Wait, zero?! No way... why isn't my hand glowing?!",
    voiceSettings: { stability: 0.0, similarity_boost: 0.75, style: 0.3, use_speaker_boost: true, speed: 1.05 },
  },
  {
    id: 'char_noah_charlie_v3',
    role: 'Noah (Charlie / eleven_v3)',
    voiceId: 'IKne3meq5aSn9XLyUdCD',
    modelId: 'eleven_v3',
    text: "[laughs] Bro, last year you couldn't even open a pickle jar!",
    voiceSettings: { stability: 0.0, similarity_boost: 0.75, style: 0.35, use_speaker_boost: true, speed: 1.08 },
  },
  {
    id: 'char_victor_harry_v3',
    role: 'Victor (Harry / eleven_v3)',
    voiceId: 'SOYHLrjzK2X1ezoPC6cr',
    modelId: 'eleven_v3',
    text: "Nine-nine-nine! Face it, Eli, you're basically an NPC!",
    voiceSettings: { stability: 0.0, similarity_boost: 0.75, style: 0.35, use_speaker_boost: true, speed: 1.05 },
  },
  {
    id: 'char_professor_bill_v3',
    role: 'Professor (Bill / eleven_v3)',
    voiceId: 'pqHfZKP75CvOlQylNhV4',
    modelId: 'eleven_v3',
    text: 'Today you turn sixteen! Step up and reveal your power!',
    voiceSettings: { stability: 0.5, similarity_boost: 0.8, style: 0.25, use_speaker_boost: true, speed: 1.03 },
  },
  {
    id: 'char_father_george_v3',
    role: 'Father (George / eleven_v3)',
    voiceId: 'JBFqnCBsd6RMkjVDRZzb',
    modelId: 'eleven_v3',
    text: "That zero shouldn't even exist. Lock the boy away.",
    voiceSettings: { stability: 0.5, similarity_boost: 0.8, style: 0.2, use_speaker_boost: true, speed: 1.0 },
  },
  {
    id: 'char_whisper_callum_v3',
    role: 'Mysterious Voice (Callum / eleven_v3)',
    voiceId: 'N2lVS1w4EtoT3dr4eOWO',
    modelId: 'eleven_v3',
    text: "[whispers] It's not a zero, Eli... look closer at your palm.",
    voiceSettings: { stability: 0.0, similarity_boost: 0.75, style: 0.25, use_speaker_boost: true, speed: 0.96 },
  },
];

async function synthesizeElevenLabs(item) {
  const outMp3 = path.join(OUT_DIR, `${item.id}.mp3`);
  const outMeta = path.join(OUT_DIR, `${item.id}.json`);
  if (fs.existsSync(outMp3) && fs.existsSync(outMeta)) {
    return { id: item.id, cached: true, chars: item.text.length, ...JSON.parse(fs.readFileSync(outMeta, 'utf8')) };
  }

  let body = {
    text: item.text,
    model_id: item.modelId,
    voice_settings: item.voiceSettings,
  };

  let res = await fetch(
    `https://api.elevenlabs.io/v1/text-to-speech/${item.voiceId}/with-timestamps?output_format=mp3_44100_128`,
    {
      method: 'POST',
      headers: {
        'xi-api-key': API_KEY,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    }
  );

  // Fallback gracefully if a model rejects specific voice_settings fields (e.g. style/speed on v3)
  if (!res.ok) {
    const errText = await res.text();
    const minimalSettings = {
      stability: item.voiceSettings.stability,
      similarity_boost: item.voiceSettings.similarity_boost,
    };
    body = { text: item.text, model_id: item.modelId, voice_settings: minimalSettings };
    res = await fetch(
      `https://api.elevenlabs.io/v1/text-to-speech/${item.voiceId}/with-timestamps?output_format=mp3_44100_128`,
      {
        method: 'POST',
        headers: {
          'xi-api-key': API_KEY,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(body),
      }
    );
    if (!res.ok) {
      const err2 = await res.text();
      throw new Error(`${item.id} failed (${res.status}): ${errText} | fallback: ${err2}`);
    }
  }

  const data = await res.json();
  const audioBuf = Buffer.from(data.audio_base64, 'base64');
  fs.writeFileSync(outMp3, audioBuf);

  const times = data.alignment?.character_end_times_seconds || [];
  const duration = times.length ? times[times.length - 1] : null;
  const meta = {
    id: item.id,
    role: item.role,
    voiceId: item.voiceId,
    modelId: item.modelId,
    text: item.text,
    chars: item.text.length,
    durationSec: duration,
    usedFallbackMinimalSettings: body.voice_settings.speed === undefined,
  };
  fs.writeFileSync(outMeta, JSON.stringify(meta, null, 2));
  return { cached: false, ...meta };
}

function generateEdgeReference() {
  const outWav = path.join(OUT_DIR, 'narrator_00_msedge_baseline.wav');
  if (fs.existsSync(outWav)) return outWav;
  const mp3Tmp = path.join(OUT_DIR, '_tmp_edge.mp3');
  execFileSync('python', [
    '-m', 'edge_tts',
    '--voice', 'en-US-AndrewMultilingualNeural',
    '--text', NARRATOR_TEXT,
    '--write-media', mp3Tmp,
  ], { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', mp3Tmp, '-ar', '44100', '-ac', '1', outWav], { stdio: 'inherit' });
  fs.unlinkSync(mp3Tmp);
  return outWav;
}

async function main() {
  generateEdgeReference();
  let totalChars = 0;
  const results = [];
  for (const item of AUDITIONS) {
    const info = await synthesizeElevenLabs(item);
    totalChars += info.chars || 0;
    results.push(info);
    console.log(`${info.id}: ${info.durationSec?.toFixed(2)}s (${info.chars} chars, fallback=${info.usedFallbackMinimalSettings})`);
  }
  fs.writeFileSync(path.join(OUT_DIR, 'audition_summary.json'), JSON.stringify({ totalChars, results }, null, 2));
  console.log(`Total ElevenLabs audition chars: ${totalChars}`);
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});

