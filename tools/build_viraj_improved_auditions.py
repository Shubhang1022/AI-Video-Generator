"""
Controlled Improvement Auditions for Viraj Storytelling Style (strictly <= 3 variations).
Preserves exact test script and existing audition files; generates 48kHz stereo -15.0 LUFS samples:
  - Variation A: Relaxed moderate speed (+6%, -1Hz), uniform trimmed breaths (<=0.35s), warm EQ
  - Variation B: Sentence-level dynamic pacing (+5%..+10%, -2Hz..+3Hz), reveal pauses (0.42-0.48s), warm EQ
  - Variation C: Continuous connected deeper chest tone (+10%, -3Hz), Viraj-style Rich & Soft EQ, selective punctuation breath pauses
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import edge_tts
import numpy as np
from faster_whisper import WhisperModel
from scipy import signal
from scipy.io import wavfile

WORKSPACE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORKSPACE))
from tools.audition_viraj_candidates import SCRIPT_HYBRID_DEVANAGARI, measure_real_acoustics

OUT_DIR = WORKSPACE / "Output" / "voice_audition" / "viraj_candidates"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SR = 48000

# Subtle Rich-and-Soft creator tone EQ: reduces boxy 450Hz nasalness, adds gentle chest (180Hz) & conversational clarity (3.2kHz)
WARM_SOFT_AF = (
    "highpass=f=75,"
    "equalizer=f=180:t=q:w=1.2:g=1.6,"
    "equalizer=f=450:t=q:w=1.3:g=-1.6,"
    "equalizer=f=3200:t=q:w=1.2:g=1.4,"
    "loudnorm=I=-15.0:TP=-1.0:LRA=7.0"
)


def master_warm_soft(src_audio: Path, dst_wav: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(src_audio),
            "-af", WARM_SOFT_AF,
            "-ar", str(SR), "-ac", "2",
            str(dst_wav),
        ],
        check=True,
    )


def shape_pauses(src_wav: Path, dst_wav: Path, normal_cap: float = 0.22, reveal_cap: float = 0.42, use_eq: bool = True) -> None:
    """Trim bloated TTS punctuation pauses softly while keeping longest dramatic beats intact."""
    sr, data = wavfile.read(str(src_wav))
    fl = data.astype(np.float32) / 32768.0
    mono = np.mean(np.abs(fl), axis=1) if fl.ndim == 2 else np.abs(fl)
    win = int(0.02 * sr)
    silent = np.array([np.mean(mono[i : i + win]) < 0.008 for i in range(0, len(mono), win)])

    # Identify silence runs
    runs = []
    i = 0
    while i < len(silent):
        j = i
        while j < len(silent) and silent[j] == silent[i]:
            j += 1
        runs.append((silent[i], i, j))
        i = j

    internal_sil_indices = [idx for idx, (is_s, s, e) in enumerate(runs) if is_s and s > 0 and e < len(silent) and (e - s) >= 8]
    # Preserve longer dramatic reveal pause on the last 2 major internal beats (FLASH / speed breaker) if selective
    reveal_set = set(internal_sil_indices[-2:]) if len(internal_sil_indices) >= 2 else set(internal_sil_indices)

    chunks = []
    for idx, (is_s, s, e) in enumerate(runs):
        if not is_s:
            chunks.append(fl[s * win : min(len(fl), e * win)])
        else:
            if s == 0 or e >= len(silent):
                take_sec = 0.06
            elif idx in reveal_set:
                take_sec = min((e - s) * 0.02, reveal_cap)
            else:
                take_sec = min((e - s) * 0.02, normal_cap)
            take_frames = max(1, int(round(take_sec / 0.02)))
            seg = fl[s * win : min(len(fl), (s + take_frames) * win)].copy()
            # Smooth 10ms ramp at pause cut edges to ensure zero clicks
            fade = min(int(0.01 * sr), len(seg) // 2)
            if fade > 0:
                seg[-fade:] *= np.linspace(1.0, 0.25, fade)[:, None] if seg.ndim == 2 else np.linspace(1.0, 0.25, fade)
            chunks.append(seg)

    out = np.concatenate(chunks, axis=0)
    tmp = dst_wav.with_name(dst_wav.stem + ".tmp.wav")
    wavfile.write(str(tmp), sr, (np.clip(out, -0.99, 0.99) * 32767.0).astype(np.int16))
    if use_eq:
        master_warm_soft(tmp, dst_wav)
    else:
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", "loudnorm=I=-15.0:TP=-1.0:LRA=7.0", "-ar", str(SR), "-ac", "2", str(dst_wav)],
            check=True,
        )
    if tmp.exists():
        tmp.unlink()


def measure_wpm_and_acoustics(wav_path: Path, whisper_model: WhisperModel) -> Dict[str, Any]:
    ac = measure_real_acoustics(wav_path)
    sr, d = wavfile.read(str(wav_path))
    fl = np.mean(d.astype(np.float32) / 32768.0, axis=1)
    fl16 = signal.resample(fl, int(len(fl) * 16000 / sr)).astype(np.float32)
    segs, _ = whisper_model.transcribe(fl16, word_timestamps=True)
    ws = [w for s in segs for w in (s.words or [])]
    act = sum(max(0.0, w.end - w.start) for w in ws)
    ac["whisper_word_count"] = len(ws)
    ac["overall_wpm"] = round(len(ws) / max(0.1, ac["duration_sec"]) * 60.0, 1)
    ac["articulation_wpm"] = round(len(ws) / max(0.1, act) * 60.0, 1)
    return ac


async def build_variation_a(wm: WhisperModel) -> Dict[str, Any]:
    raw_mp3 = OUT_DIR / "varA.raw.mp3"
    raw_wav = OUT_DIR / "varA.raw.wav"
    out_wav = OUT_DIR / "09_madhur_varA_relaxed_warm.wav"
    comm = edge_tts.Communicate(SCRIPT_HYBRID_DEVANAGARI, "hi-IN-MadhurNeural", rate="+6%", pitch="-1Hz")
    await comm.save(str(raw_mp3))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw_mp3), "-ar", str(SR), "-ac", "2", str(raw_wav)], check=True)
    shape_pauses(raw_wav, out_wav, normal_cap=0.30, reveal_cap=0.40, use_eq=True)
    raw_mp3.unlink(missing_ok=True); raw_wav.unlink(missing_ok=True)
    return {
        "id": "09_madhur_varA_relaxed_warm",
        "filename": out_wav.name,
        "engine": "edge_tts (hi-IN-MadhurNeural)",
        "settings": "Single-pass rate=+6%, pitch=-1Hz, warm-soft EQ, pause cap 0.30-0.40s",
        "wav": str(out_wav),
        "metrics": measure_wpm_and_acoustics(out_wav, wm),
    }


async def build_variation_b(wm: WhisperModel) -> Dict[str, Any]:
    # Sentence-level emotional pacing + dynamic reveals tuned cleanly toward Viraj's 150 WPM storytelling rhythm
    beats = [
        {"text": "सोचो अगर पैदल तेज़ चलना, crime बन जाए!", "rate": "+6%", "pitch": "-1Hz", "pause": 0.30},
        {"text": "रोहन पाँच minute late था, तो जल्दी चलने लगा।", "rate": "+9%", "pitch": "+0Hz", "pause": 0.24},
        {"text": "पर भाई, हर pole पे speed camera लगा था...", "rate": "+5%", "pitch": "-2Hz", "pause": 0.42},
        {"text": "जैसे ही speed बढ़ी, FLASH!", "rate": "+11%", "pitch": "+2Hz", "pause": 0.24},
        {"text": "सीधा दो हज़ार का challan!", "rate": "+7%", "pitch": "-1Hz", "pause": 0.48},
        {"text": "और भागते-भागते सामने आ गया, speed breaker...", "rate": "+10%", "pitch": "+1Hz", "pause": 0.44},
        {"text": "और रोहन का skateboard, सीधा हवा में!", "rate": "+5%", "pitch": "-1Hz", "pause": 0.08},
    ]
    parts = []
    for idx, b in enumerate(beats):
        mp3 = OUT_DIR / f"varB_{idx}.mp3"
        wav = OUT_DIR / f"varB_{idx}.wav"
        comm = edge_tts.Communicate(b["text"], "hi-IN-MadhurNeural", rate=b["rate"], pitch=b["pitch"])
        await comm.save(str(mp3))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", str(SR), "-ac", "2", str(wav)], check=True)
        sr, data = wavfile.read(str(wav))
        fl = data.astype(np.float32) / 32768.0
        mono = np.mean(np.abs(fl), axis=1)
        act = np.where(mono > 0.010)[0]
        if len(act):
            s = max(0, act[0] - int(0.02 * sr))
            e = min(len(fl), act[-1] + int(0.03 * sr))
            fl = fl[s:e]
        fade = min(int(0.015 * sr), len(fl) // 4)
        if fade > 0:
            fl[:fade] *= np.linspace(0, 1, fade)[:, None]
            fl[-fade:] *= np.linspace(1, 0, fade)[:, None]
        parts.append(fl)
        if b["pause"] > 0:
            parts.append(np.zeros((int(b["pause"] * sr), 2), dtype=np.float32))
        mp3.unlink(missing_ok=True); wav.unlink(missing_ok=True)

    combined = np.concatenate(parts, axis=0)
    raw_comb = OUT_DIR / "varB.comb.wav"
    out_wav = OUT_DIR / "10_madhur_varB_sentence_beats.wav"
    wavfile.write(str(raw_comb), SR, (np.clip(combined, -0.99, 0.99) * 32767.0).astype(np.int16))
    master_warm_soft(raw_comb, out_wav)
    raw_comb.unlink(missing_ok=True)
    return {
        "id": "10_madhur_varB_sentence_beats",
        "filename": out_wav.name,
        "engine": "edge_tts (hi-IN-MadhurNeural)",
        "settings": "Sentence-level pacing: rate +5%..+11%, pitch -2Hz..+2Hz, reveal pauses 0.42-0.48s, warm-soft EQ",
        "wav": str(out_wav),
        "metrics": measure_wpm_and_acoustics(out_wav, wm),
    }


async def build_variation_c(wm: WhisperModel) -> Dict[str, Any]:
    # Continuous single-pass Viraj-inspired deeper warmth + punctuation tuning for emphasis pauses WITHOUT stitching cuts
    tuned_script = (
        "सोचो अगर पैदल तेज़ चलना, crime बन जाए! "
        "रोहन पाँच minute late था, तो जल्दी चलने लगा... "
        "पर भाई, हर pole पे speed camera लगा था। "
        "जैसे ही speed बढ़ी, FLASH! सीधा दो हज़ार का challan! "
        "और भागते-भागते सामने आ गया, speed breaker... और रोहन का skateboard, सीधा हवा में!"
    )
    raw_mp3 = OUT_DIR / "varC.raw.mp3"
    raw_wav = OUT_DIR / "varC.raw.wav"
    out_wav = OUT_DIR / "11_madhur_varC_viraj_cadence_eq.wav"
    comm = edge_tts.Communicate(tuned_script, "hi-IN-MadhurNeural", rate="+10%", pitch="-3Hz")
    await comm.save(str(raw_mp3))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw_mp3), "-ar", str(SR), "-ac", "2", str(raw_wav)], check=True)
    # Tighter 0.20s routine breaks, 0.46s reveal pauses preserved cleanly
    shape_pauses(raw_wav, out_wav, normal_cap=0.20, reveal_cap=0.46, use_eq=True)
    raw_mp3.unlink(missing_ok=True); raw_wav.unlink(missing_ok=True)
    return {
        "id": "11_madhur_varC_viraj_cadence_eq",
        "filename": out_wav.name,
        "engine": "edge_tts (hi-IN-MadhurNeural)",
        "settings": "Continuous single-pass + punctuation pauses, rate=+10%, pitch=-3Hz (rich chest tone), selective pause 0.20/0.46s, warm-soft EQ",
        "wav": str(out_wav),
        "metrics": measure_wpm_and_acoustics(out_wav, wm),
    }


async def main():
    wm = WhisperModel("base", device="cpu", compute_type="int8")
    results = [
        await build_variation_a(wm),
        await build_variation_b(wm),
        await build_variation_c(wm),
    ]
    out_json = OUT_DIR / "viraj_improved_variations.json"
    out_json.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated {len(results)} controlled variations -> {out_json}")
    for r in results:
        m = r["metrics"]
        print(f"  {r['filename']:36s} | {m['duration_sec']:5.2f}s | WPM(art)={m['articulation_wpm']:5.1f} | F0={m['median_f0_hz']}Hz (IQR={m['f0_iqr_hz']}) | pauses={m['internal_pauses_over_180ms']} {m['pause_durations_sec']} | sil={m['silence_ratio_pct']}%")


if __name__ == "__main__":
    asyncio.run(main())

