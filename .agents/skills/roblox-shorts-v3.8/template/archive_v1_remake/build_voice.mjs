import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync, spawnSync } from 'node:child_process'
import { MsEdgeTTS, OUTPUT_FORMAT } from 'msedge-tts'
import { ffmpegPath } from './lib/ffmpeg.mjs'

const ROOT = path.dirname(fileURLToPath(import.meta.url))
const SR = 44100

function readWavDuration(wavPath) {
  const buf = fs.readFileSync(wavPath)
  // Find 'data' chunk in WAV header to get exact PCM duration
  let off = 12
  while (off + 8 <= buf.length) {
    const id = buf.toString('ascii', off, off + 4)
    const size = buf.readUInt32LE(off + 4)
    if (id === 'data') {
      // Check channels & sampleRate from fmt chunk (standard 16-bit PCM = 2 bytes/sample/ch)
      const ch = buf.readUInt16LE(22) || 1
      const rate = buf.readUInt32LE(24) || SR
      const bits = buf.readUInt16LE(34) || 16
      return size / (rate * ch * (bits / 8))
    }
    off += 8 + size
  }
  return 0
}

function makeSilenceWav(outPath, durSec) {
  const ff = FF_BIN
  const d = Math.max(0.02, Number(durSec))
  execFileSync(ff, [
    '-v', 'error', '-y',
    '-f', 'lavfi', '-i', `anullsrc=r=${SR}:cl=mono`,
    '-t', d.toFixed(4),
    '-ar', String(SR), '-ac', '1',
    outPath
  ])
}

async function synthEdge(text, voice, pitch = '+0Hz', rate = '+0%') {
  let lastErr = null
  for (let attempt = 1; attempt <= 4; attempt++) {
    const tts = new MsEdgeTTS()
    try {
      await tts.setMetadata(voice, OUTPUT_FORMAT.AUDIO_24KHZ_48KBITRATE_MONO_MP3, { wordBoundaryEnabled: true })
      const { audioStream, metadataStream } = tts.toStream(text, { pitch, rate })
      const chunks = []
      const metas = []
      audioStream.on('data', (c) => chunks.push(c))
      metadataStream.on('data', (c) => metas.push(c))
      await new Promise((resolve, reject) => {
        audioStream.on('end', resolve)
        audioStream.on('error', reject)
      })
      const words = []
      for (const m of metas) {
        try {
          const parsed = JSON.parse(m.toString())
          for (const item of parsed.Metadata || []) {
            if (item.Type === 'WordBoundary' && item.Data?.text?.Text) {
              const s = Number(item.Data.Offset) / 1e7
              const e = (Number(item.Data.Offset) + Number(item.Data.Duration)) / 1e7
              words.push([String(item.Data.text.Text), s, e])
            }
          }
        } catch {}
      }
      try { tts.close?.() } catch {}
      return { mp3: Buffer.concat(chunks), words }
    } catch (err) {
      lastErr = err
      try { tts.close?.() } catch {}
      console.warn(`  EdgeTTS attempt ${attempt}/4 failed (${err?.message ?? err}), retrying...`)
      await new Promise((r) => setTimeout(r, attempt * 600))
    }
  }
  throw lastErr
}

function biquad(x, type, f, sr, q = 0.707) {
  const w = (2 * Math.PI * f) / sr
  const al = Math.sin(w) / (2 * q)
  const c = Math.cos(w)
  const a0 = 1 + al
  const b = type === 'lp'
    ? [(1 - c) / 2, 1 - c, (1 - c) / 2]
    : [(1 + c) / 2, -(1 + c), (1 + c) / 2]
  const a1 = -2 * c
  const a2 = 1 - al
  const y = new Float32Array(x.length)
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0
  for (let i = 0; i < x.length; i++) {
    const v = x[i]
    const o = (b[0] * v + b[1] * x1 + b[2] * x2 - a1 * y1 - a2 * y2) / a0
    x2 = x1; x1 = v; y2 = y1; y1 = o
    y[i] = o
  }
  return y
}

function buildMouthData(mp3Path, outPath, fps = 30) {
  const M_SR = 16000
  const r = spawnSync(FF_BIN, ['-v', 'error', '-i', mp3Path, '-f', 'f32le', '-ac', '1', '-ar', String(M_SR), '-'], { maxBuffer: 1 << 30 })
  if (r.status !== 0) throw new Error('Failed to decode voice.mp3 for mouth.json')
  const x = new Float32Array(r.stdout.buffer, r.stdout.byteOffset, Math.floor(r.stdout.length / 4))
  const low = biquad(biquad(x, 'hp', 200, M_SR), 'lp', 900, M_SR)
  const high = biquad(biquad(x, 'hp', 2200, M_SR), 'lp', 5500, M_SR)
  const hop = M_SR / fps
  const n = Math.ceil(x.length / hop)
  const rms = [], lo = [], hi = []
  for (let f = 0; f < n; f++) {
    let a = 0, b = 0, c = 0
    const s = Math.floor(f * hop)
    const e = Math.min(x.length, Math.floor(s + hop * 1.5))
    for (let i = s; i < e; i++) {
      a += x[i] * x[i]
      b += low[i] * low[i]
      c += high[i] * high[i]
    }
    const m = Math.max(1, e - s)
    rms.push(Math.sqrt(a / m))
    lo.push(Math.sqrt(b / m))
    hi.push(Math.sqrt(c / m))
  }
  const active = rms.filter((v) => v > 0.008).sort((a, b) => a - b)
  const ref = active.length ? active[Math.min(active.length - 1, Math.floor(active.length * 0.85))] : 0.1
  let prev = 0
  const frames = []
  const r2 = (v) => Math.round(v * 100) / 100
  for (let f = 0; f < n; f++) {
    const raw = Math.min(1, Math.max(0, (rms[f] - 0.012) / Math.max(0.02, ref - 0.012)))
    // Fast attack, slightly slower natural jaw close
    const open = raw > prev ? prev + (raw - prev) * 0.72 : prev * 0.56 + raw * 0.44
    prev = open < 0.025 ? 0 : open
    const tot = lo[f] + hi[f] + 1e-6
    const wide = prev > 0.04 ? Math.min(0.65, (hi[f] / tot) * prev * 0.9) : 0
    const round = prev > 0.04 ? Math.min(0.65, (lo[f] / tot) * prev * 0.65) : 0
    frames.push([r2(prev), r2(wide), r2(round)])
  }
  fs.writeFileSync(outPath, JSON.stringify({ fps, frames }))
}

function fmtSrtTime(sec) {
  const ms = Math.max(0, Math.round(sec * 1000))
  const h = Math.floor(ms / 3600000)
  const m = Math.floor((ms % 3600000) / 60000)
  const s = Math.floor((ms % 60000) / 1000)
  const r = ms % 1000
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')},${String(r).padStart(3, '0')}`
}

function mapDisplayWords(displayLine, measuredWords, actualDur) {
  const dispTokens = String(displayLine).trim().split(/\s+/).filter(Boolean)
  if (!measuredWords.length) {
    const step = actualDur / Math.max(1, dispTokens.length)
    return dispTokens.map((w, idx) => ({
      word: w,
      start: Number((idx * step).toFixed(3)),
      end: Number(((idx + 0.92) * step).toFixed(3))
    }))
  }
  // Map measured timings onto display tokens smoothly
  const lastEnd = measuredWords[measuredWords.length - 1][2]
  const rawSpan = Math.max(0.05, lastEnd)
  // Reserve tiny natural tail; if actualDur > rawSpan we keep proportional within spoken region
  const scale = actualDur < rawSpan ? (actualDur - 0.02) / rawSpan : 1.0
  if (dispTokens.length === measuredWords.length) {
    return dispTokens.map((w, idx) => ({
      word: w,
      start: Number((measuredWords[idx][1] * scale).toFixed(3)),
      end: Number((measuredWords[idx][2] * scale).toFixed(3))
    }))
  }
  // Proportional fallback when token counts differ (e.g., expanded numbers or hyphenated laugh)
  const t0 = measuredWords[0][1] * scale
  const t1 = Math.min(actualDur - 0.02, measuredWords[measuredWords.length - 1][2] * scale)
  const span = Math.max(0.05, t1 - t0)
  const weights = dispTokens.map((w) => Math.max(2, w.replace(/[^a-z0-9]/gi, '').length))
  const totalW = weights.reduce((a, b) => a + b, 0)
  let acc = 0
  return dispTokens.map((w, idx) => {
    const ws = t0 + (acc / totalW) * span
    acc += weights[idx]
    const we = t0 + (acc / totalW) * span
    return { word: w, start: Number(ws.toFixed(3)), end: Number(we.toFixed(3)) }
  })
}

const FF_BIN = await ffmpegPath().catch(() => 'ffmpeg')
const storyPath = path.join(ROOT, 'story.json')
const story = JSON.parse(fs.readFileSync(storyPath, 'utf8').replace(/^\uFEFF/, ''))

const vdir = path.join(ROOT, 'voice')
const s1dir = path.join(vdir, 'stems_1x')
const s2dir = path.join(vdir, 'stems_135x')
const chdir = path.join(vdir, 'characters')
const tmpdir = path.join(vdir, '_tmp')
for (const d of [vdir, s1dir, s2dir, chdir, tmpdir]) {
  fs.mkdirSync(d, { recursive: true })
}
// Clean old temporary/stem files so stale beats never linger
for (const d of [s1dir, s2dir, chdir, tmpdir]) {
  for (const f of fs.readdirSync(d)) fs.unlinkSync(path.join(d, f))
}

const defaultStretch = Number(story.stretch ?? 1.35)
const defaultVoice = story.voice ?? 'en-US-AndrewMultilingualNeural'
const targetDuration = Number(story.targetDuration ?? 0) // e.g., 60.0

const concat1x = []
const concat135x = []
const beatRecords = []

console.log(`Synthesizing ${story.beats.length} beats (default stretch=${defaultStretch}x via rubberband)...`)

for (const [i, beat] of story.beats.entries()) {
  const speaker = String(beat.speaker ?? 'narrator').toLowerCase().replace(/[^a-z0-9_-]/g, '')
  const voice = beat.voice ?? defaultVoice
  const pitch = beat.pitch ?? '+0Hz'
  const rate = beat.rate ?? '+0%'
  const stretch = Number(beat.stretch ?? defaultStretch)
  const pause = Number(beat.pause ?? 0.16)
  const spokenText = String(beat.spoken ?? beat.line).trim()
  const idxTag = String(i + 1).padStart(2, '0')
  const wav1x = path.join(s1dir, `beat_${idxTag}_${speaker}.wav`)
  const wav135 = path.join(s2dir, `beat_${idxTag}_${speaker}.wav`)
  const rawMp3 = path.join(tmpdir, `raw_${idxTag}.mp3`)
  const rawWav = path.join(tmpdir, `raw_${idxTag}.wav`)

  let measuredWords = []

  if (beat.fx === 'crowd') {
    const choir = [
      ['en-US-GuyNeural', '+3Hz', '+2%'],
      ['en-US-JennyNeural', '+6Hz', '+2%'],
      ['en-US-AriaNeural', '-2Hz', '+2%'],
      ['en-CA-LiamNeural', '+4Hz', '+2%'],
      ['en-US-AndrewNeural', '-4Hz', '+2%'],
    ]
    const parts = []
    for (let k = 0; k < choir.length; k++) {
      const res = await synthEdge(spokenText, choir[k][0], choir[k][1], choir[k][2])
      if (k === 0) measuredWords = res.words
      const pm = path.join(tmpdir, `c_${idxTag}_${k}.mp3`)
      const pw = path.join(tmpdir, `c_${idxTag}_${k}.wav`)
      fs.writeFileSync(pm, res.mp3)
      const w0 = res.words.length ? Math.max(0, res.words[0][1] - 0.03) : 0
      const w1 = res.words.length ? res.words[res.words.length - 1][2] + 0.35 : 4
      execFileSync(FF_BIN, ['-v', 'error', '-y', '-ss', String(w0), '-to', String(w1), '-i', pm, '-ar', String(SR), '-ac', '1', pw])
      parts.push(pw)
    }
    execFileSync(FF_BIN, [
      '-v', 'error', '-y',
      '-i', parts[0], '-i', parts[1], '-i', parts[2], '-i', parts[3], '-i', parts[4],
      '-filter_complex',
      '[1]adelay=14|14[d1];[2]adelay=28|28[d2];[3]adelay=9|9[d3];[4]adelay=22|22[d4];[0][d1][d2][d3][d4]amix=inputs=5:normalize=0,volume=0.58,aecho=0.8:0.7:38:0.22,highpass=f=110,afade=t=in:d=0.015',
      '-ar', String(SR), '-ac', '1', rawWav
    ])
    if (measuredWords.length) {
      const lead = Math.max(0, measuredWords[0][1] - 0.03)
      measuredWords = measuredWords.map(([w, s, e]) => [w, Math.max(0, s - lead), Math.max(0.02, e - lead)])
    }
  } else {
    const res = await synthEdge(spokenText, voice, pitch, rate)
    fs.writeFileSync(rawMp3, res.mp3)
    const lead = res.words.length ? Math.max(0, res.words[0][1] - 0.035) : 0
    // Cut slightly past EdgeTTS last word + 0.30s (or full MP3 end) so last phoneme NEVER clips!
    const rawTotalDur = (() => {
      execFileSync(FF_BIN, ['-v', 'error', '-y', '-i', rawMp3, '-ar', String(SR), '-ac', '1', rawWav])
      return readWavDuration(rawWav)
    })()
    const tailEnd = res.words.length ? Math.min(rawTotalDur, res.words[res.words.length - 1][2] + 0.14) : rawTotalDur
    const cutWav = path.join(tmpdir, `cut_${idxTag}.wav`)
    const fadeStart = Math.max(0, tailEnd - lead - 0.03)
    execFileSync(FF_BIN, [
      '-v', 'error', '-y',
      '-ss', lead.toFixed(4), '-to', tailEnd.toFixed(4),
      '-i', rawWav,
      '-af', `afade=t=in:d=0.01,afade=t=out:st=${fadeStart.toFixed(4)}:d=0.03`,
      '-ar', String(SR), '-ac', '1', cutWav
    ])
    fs.copyFileSync(cutWav, rawWav)
    measuredWords = res.words.map(([w, s, e]) => [w, Math.max(0, s - lead), Math.max(0.02, e - lead)])
  }

  // Save clean 1.0x beat stem (normalize peak/loudness gently to consistent voice baseline before stretch)
  let post1x = 'loudnorm=I=-16:TP=-2.0:LRA=9'
  if (beat.fx === 'machine') {
    post1x = 'highpass=f=320,lowpass=f=3300,aecho=0.8:0.65:26:0.32,loudnorm=I=-15:TP=-2.0:LRA=8'
  } else if (beat.fx === 'whisper') {
    post1x = 'aecho=0.82:0.75:58:0.38,lowpass=f=4800,loudnorm=I=-16.5:TP=-2.0:LRA=9'
  }
  execFileSync(FF_BIN, ['-v', 'error', '-y', '-i', rawWav, '-af', post1x, '-ar', String(SR), '-ac', '1', wav1x])
  const dur1x = readWavDuration(wav1x)

  // Apply pitch-preserving FFmpeg rubberband time stretch -> 1.35x beat stem
  const stretchFilter = Math.abs(stretch - 1.0) > 0.005
    ? `rubberband=tempo=${stretch}:pitchq=quality,loudnorm=I=-16:TP=-2.0:LRA=9`
    : 'anull'
  execFileSync(FF_BIN, ['-v', 'error', '-y', '-i', wav1x, '-af', stretchFilter, '-ar', String(SR), '-ac', '1', wav135])
  const dur135 = readWavDuration(wav135)

  // Re-map word timestamps strictly onto actual stretched clip duration
  const stretchedMeasured = measuredWords.map(([w, s, e]) => [w, s * (dur135 / Math.max(0.05, dur1x)), e * (dur135 / Math.max(0.05, dur1x))])
  const finalWords = mapDisplayWords(beat.line, stretchedMeasured, dur135)

  beatRecords.push({
    index: i,
    speaker,
    voice,
    stretch,
    pause,
    dur1x,
    dur135,
    wav1x,
    wav135,
    line: beat.line,
    words: finalWords
  })
  console.log(`  beat ${idxTag} [${speaker}] 1x=${dur1x.toFixed(2)}s -> ${stretch}x=${dur135.toFixed(2)}s (+pause ${pause.toFixed(2)}s): "${beat.line}"`)
}

// Compute cursor offsets on the final 1.35x timeline
let cursor1x = 0
let cursor135x = 0
for (let i = 0; i < beatRecords.length; i++) {
  const b = beatRecords[i]
  b.start1x = cursor1x
  b.end1x = cursor1x + b.dur1x
  b.start = Number(cursor135x.toFixed(3))
  b.end = Number((cursor135x + b.dur135).toFixed(3))
  b.words = b.words.map((w) => ({
    word: w.word,
    start: Number((b.start + w.start).toFixed(3)),
    end: Number((b.start + w.end).toFixed(3))
  }))
  concat1x.push(b.wav1x)
  concat135x.push(b.wav135)
  cursor1x += b.dur1x
  cursor135x += b.dur135

  const gap = (i === beatRecords.length - 1) ? 0.5 : b.pause
  if (gap > 0.01) {
    const gap1xPath = path.join(tmpdir, `gap1x_${i}.wav`)
    const gap135Path = path.join(tmpdir, `gap135_${i}.wav`)
    makeSilenceWav(gap1xPath, gap * b.stretch)
    makeSilenceWav(gap135Path, gap)
    concat1x.push(gap1xPath)
    concat135x.push(gap135Path)
    cursor1x += gap * b.stretch
    cursor135x += gap
  }
}

// Pad or verify targetDuration (e.g., 60.00s = 1800 frames @ 30fps)
if (targetDuration > 0) {
  const diff = targetDuration - cursor135x
  if (diff < -0.05) {
    console.warn(`WARNING: Natural dialogue (${cursor135x.toFixed(2)}s) exceeds targetDuration (${targetDuration}s) by ${(-diff).toFixed(2)}s! Tighten lines or pauses.`)
  } else if (diff > 0.02) {
    const padWav = path.join(tmpdir, 'end_pad.wav')
    makeSilenceWav(padWav, diff)
    concat135x.push(padWav)
    cursor135x += diff
    console.log(`Added ${diff.toFixed(3)}s closing cinematic pad -> exact total ${cursor135x.toFixed(3)}s`)
  }
}

function concatWavs(list, outWav) {
  const listTxt = path.join(tmpdir, `list_${path.basename(outWav)}.txt`)
  fs.writeFileSync(listTxt, list.map((f) => `file '${f.replace(/\\/g, '/').replace(/'/g, "'\\''")}'`).join('\n') + '\n')
  execFileSync(FF_BIN, ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', listTxt, '-ar', String(SR), '-ac', '1', outWav])
}

const master1x = path.join(vdir, 'voice_1x.wav')
const master135 = path.join(vdir, 'voice_1.35x.wav')
const masterMp3 = path.join(vdir, 'voice.mp3')

concatWavs(concat1x, master1x)
concatWavs(concat135x, master135)

// Force exact duration sample match if targetDuration specified
const totalDur = targetDuration > 0 ? targetDuration : readWavDuration(master135)
if (targetDuration > 0) {
  const exactWav = path.join(tmpdir, 'exact_135.wav')
  execFileSync(FF_BIN, [
    '-v', 'error', '-y', '-i', master135,
    '-af', `apad,atrim=0:${targetDuration.toFixed(4)}`,
    '-ar', String(SR), '-ac', '1', exactWav
  ])
  fs.copyFileSync(exactWav, master135)
}

execFileSync(FF_BIN, ['-v', 'error', '-y', '-i', master135, '-c:a', 'libmp3lame', '-b:a', '192k', masterMp3])

// Export isolated per-character timeline stems aligned to exact 60s master timeline
const speakers = [...new Set(beatRecords.map((b) => b.speaker))]
for (const spk of speakers) {
  const spkBeats = beatRecords.filter((b) => b.speaker === spk)
  const spkOut = path.join(chdir, `${spk}.wav`)
  const spkSegs = []
  let t = 0
  for (let idx = 0; idx < spkBeats.length; idx++) {
    const sb = spkBeats[idx]
    if (sb.start - t > 0.005) {
      const sil = path.join(tmpdir, `ss_${spk}_${idx}.wav`)
      makeSilenceWav(sil, sb.start - t)
      spkSegs.push(sil)
    }
    spkSegs.push(sb.wav135)
    t = sb.start + sb.dur135
  }
  if (totalDur - t > 0.005) {
    const silEnd = path.join(tmpdir, `ss_${spk}_end.wav`)
    makeSilenceWav(silEnd, totalDur - t)
    spkSegs.push(silEnd)
  }
  concatWavs(spkSegs, spkOut)
  execFileSync(FF_BIN, ['-v', 'error', '-y', '-i', spkOut, '-af', `apad,atrim=0:${totalDur.toFixed(4)}`, '-ar', String(SR), '-ac', '1', path.join(tmpdir, `trim_${spk}.wav`)])
  fs.copyFileSync(path.join(tmpdir, `trim_${spk}.wav`), spkOut)
}

// Write timing.json
const timing = {
  provider: 'free',
  engine: 'msedge-tts + ffmpeg rubberband pitch-preserving time stretch',
  stretchDefault: defaultStretch,
  voice: defaultVoice,
  duration: Number(totalDur.toFixed(3)),
  lines: beatRecords.map((b) => ({
    index: b.index,
    speaker: b.speaker,
    voice: b.voice,
    stretch: b.stretch,
    text: b.line,
    start: b.start,
    end: b.end,
    words: b.words
  }))
}
fs.writeFileSync(path.join(vdir, 'timing.json'), JSON.stringify(timing, null, 1))

// Write SRT subtitles
const srtLines = beatRecords.map((b, idx) => `${idx + 1}\n${fmtSrtTime(b.start)} --> ${fmtSrtTime(b.end)}\n${b.line}\n`).join('\n')
fs.writeFileSync(path.join(vdir, 'subtitles.srt'), srtLines)

// Build 30fps lip-sync mouth.json directly from final stretched voice.mp3
buildMouthData(masterMp3, path.join(vdir, 'mouth.json'), 30)

// Clean temporary scratch files
fs.rmSync(tmpdir, { recursive: true, force: true })

console.log(`DONE: voice/voice.mp3 (${readWavDuration(master135).toFixed(3)}s), timing.json (${beatRecords.length} lines), mouth.json, subtitles.srt, ${speakers.length} character stems in voice/characters/`)
process.exit(0)

