"""Universal Voice Director & Word Boundary Generator for Illustrated Storytelling
Supports:
- English (warm Indian English or US English)
- Hindi (natural Indian Hindi: Madhur / Swara)
- Hinglish
Extracts precise word timestamps and exports narration.wav, lines.json, words.json, and subtitles.srt.
"""

import asyncio
import edge_tts
import json
import os
import shutil
import subprocess
import sys
import numpy as np
from scipy.io import wavfile

SR = 24000

def trim_silence_with_offset(audio, sr, thr=0.01):
    idx = np.where(np.abs(audio) > thr * np.max(np.abs(audio)))[0]
    if not len(idx):
        return audio, 0.0
    start = max(0, idx[0] - int(0.015 * sr))
    end = min(len(audio), idx[-1] + int(0.03 * sr))
    lead_trim = start / sr
    return audio[start:end], lead_trim

def format_srt_time(sec):
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms >= 1000:
        s += 1
        ms = 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

async def build(config_path='script.json'):
    with open(config_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)

    voice = cfg.get('voice', 'en-IN-PrabhatNeural')
    lines_cfg = cfg.get('lines', [])
    lead_in = cfg.get('lead', 0.3)
    target_dur = cfg.get('target_duration', 30.0)

    os.makedirs('data/tmp', exist_ok=True)
    all_words = []
    rendered_lines = []

    cur_time = lead_in
    for idx, item in enumerate(lines_cfg):
        mp3_path = f"data/tmp/line_{idx}.mp3"
        wav_path = f"data/tmp/line_{idx}.wav"

        rate = item.get('rate', '+12%')
        pitch = item.get('pitch', '-1Hz')

        comm = edge_tts.Communicate(
            item['text'],
            voice,
            rate=rate,
            pitch=pitch,
            boundary='WordBoundary'
        )

        audio_bytes = bytearray()
        raw_words = []
        async for chunk in comm.stream():
            if chunk['type'] == 'audio':
                audio_bytes.extend(chunk['data'])
            elif chunk['type'] == 'WordBoundary':
                raw_words.append({
                    'w': chunk['text'],
                    's': chunk['offset'] / 1e7,
                    'dur': chunk['duration'] / 1e7
                })

        with open(mp3_path, 'wb') as f:
            f.write(audio_bytes)

        subprocess.check_call([
            'ffmpeg', '-y', '-v', 'error',
            '-i', mp3_path,
            '-ar', str(SR),
            '-ac', '1',
            wav_path
        ])

        sr, data = wavfile.read(wav_path)
        float_data = data.astype(np.float32) / 32768.0
        trimmed, lead_trim = trim_silence_with_offset(float_data, SR)
        dur = len(trimmed) / SR

        line_words = []
        for w in raw_words:
            adj_s = max(0.0, w['s'] - lead_trim)
            adj_e = adj_s + w['dur']
            line_words.append({
                'w': w['w'],
                'line': idx,
                's': adj_s,
                'e': adj_e
            })

        st = item.get('target_start', cur_time)
        rendered_lines.append({
            'index': idx,
            'text': item['text'],
            'start': st,
            'audio': trimmed,
            'duration': dur,
            'words': line_words
        })
        print(f"Line {idx+1}: {st:.2f}s -> {st+dur:.2f}s ({dur:.2f}s) | {item['text']}")
        cur_time = st + dur + item.get('gap', 0.5)

    final_dur = max(target_dur, cur_time + cfg.get('outro', 1.0))
    total_samples = int(final_dur * SR)
    full_audio = np.zeros(total_samples, dtype=np.float32)
    lines_out = []

    for rl in rendered_lines:
        st = rl['start']
        audio = rl['audio']
        dur = rl['duration']
        en = min(final_dur, st + dur)

        start_samp = int(st * SR)
        end_samp = min(total_samples, start_samp + len(audio))
        full_audio[start_samp:end_samp] += audio[:end_samp - start_samp]

        lines_out.append({
            'i': rl['index'],
            'text': rl['text'],
            'start': round(st, 3),
            'end': round(en, 3)
        })

        for w in rl['words']:
            all_words.append({
                'w': w['w'],
                'line': rl['index'],
                's': round(st + w['s'], 3),
                'e': round(st + w['e'], 3)
            })

    # Normalize audio
    peak = np.max(np.abs(full_audio))
    if peak > 0:
        full_audio = full_audio / peak * 0.95

    # Export narration.wav
    int_audio = (full_audio * 32767.0).astype(np.int16)
    wavfile.write('data/narration.wav', SR, int_audio)
    print(f"Saved data/narration.wav ({final_dur:.2f}s)")

    # Export lines.json
    lines_payload = {
        "duration": round(final_dur, 2),
        "voice": voice,
        "lines": lines_out
    }
    with open('data/lines.json', 'w', encoding='utf-8') as f:
        json.dump(lines_payload, f, indent=2, ensure_ascii=False)

    # Export words.json
    with open('data/words.json', 'w', encoding='utf-8') as f:
        json.dump(all_words, f, indent=2, ensure_ascii=False)

    # Export subtitles.srt
    srt_lines = []
    for s_idx, lo in enumerate(lines_out, 1):
        st_str = format_srt_time(lo['start'])
        en_str = format_srt_time(lo['end'])
        srt_lines.append(f"{s_idx}\n{st_str} --> {en_str}\n{lo['text']}\n")

    with open('data/subtitles.srt', 'w', encoding='utf-8') as f:
        f.write("\n".join(srt_lines))
    print("Exported data/lines.json, data/words.json, and data/subtitles.srt")

if __name__ == '__main__':
    asyncio.run(build())

