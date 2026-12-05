"""
Roblox Brainrot Voice Direction — Standardized 15-20s Hinglish Audition Suite & Acoustic Analyzer.
Generates candidate narration samples across free/local TTS engines on Windows 11 (8 GB RAM safe)
and measures real acoustic signals cleanly (never fabricates unmeasured metrics).
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

import edge_tts
import numpy as np
from scipy import signal
from scipy.io import wavfile

WORKSPACE = Path(__file__).resolve().parent.parent
OUT_DIR = WORKSPACE / "Output" / "voice_audition" / "viraj_candidates"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SR = 48000

FACELESS_PY = Path(r"C:\Users\HP\.faceless-shorts\venv\Scripts\python.exe")
KOKORO_MODEL = Path(r"C:\Users\HP\.faceless-shorts\kokoro\kokoro-v1.0.onnx")
KOKORO_VOICES = Path(r"C:\Users\HP\.faceless-shorts\kokoro\voices-v1.0.bin")

# Consistent 15-20s Hinglish storytelling test script covering hook, rules, reveal pause, flash reaction, and comedic payoff!
SCRIPT_HYBRID_DEVANAGARI = (
    "सोचो अगर पैदल तेज़ चलना crime बन जाए! रोहन पाँच minute late था, तो जल्दी चलने लगा। "
    "पर भाई, हर pole पे speed camera लगा था... जैसे ही speed बढ़ी, FLASH! सीधा दो हज़ार का challan! "
    "और भागते-भागते सामने आ गया speed breaker... और रोहन का skateboard सीधा हवा में!"
)

SCRIPT_ROMAN_HINGLISH = (
    "Socho agar paidal tez chalna crime ban jaye! Rohan paanch minute late tha, toh jaldi chalne laga. "
    "Par bhai, har pole pe speed camera laga tha... jaise hi speed badhi, FLASH! Seedha do hazaar ka challan! "
    "Aur bhaagte-bhaagte saamne aa gaya speed breaker... aur Rohan ka skateboard seedha hawa mein!"
)


def master_to_48k_lufs15(src_audio: Path, dst_wav: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(src_audio),
            "-af", "highpass=f=75,loudnorm=I=-15.0:TP=-1.0:LRA=7.0",
            "-ar", str(SR), "-ac", "2",
            str(dst_wav),
        ],
        check=True,
    )


def measure_real_acoustics(wav_path: Path) -> Dict[str, Any]:
    """Measure real objective acoustic features directly from waveform (zero guesswork)."""
    sr, data = wavfile.read(str(wav_path))
    fl = data.astype(np.float32) / 32768.0
    if fl.ndim == 2:
        mono = np.mean(fl, axis=1)
    else:
        mono = fl
    dur = len(mono) / float(sr)
    rms = float(np.sqrt(np.mean(mono ** 2) + 1e-12))
    peak = float(np.max(np.abs(mono)) + 1e-12)

    # Frame energy @ 20ms for pause & active-speech ratio
    hop = int(0.02 * sr)
    frames = [mono[i : i + hop] for i in range(0, len(mono) - hop, hop)]
    frame_rms = np.array([float(np.sqrt(np.mean(fr ** 2) + 1e-12)) for fr in frames])
    thr = max(0.015, rms * 0.22)
    silent = frame_rms < thr
    silence_ratio = float(np.mean(silent))

    # Count distinct pauses >= 180ms inside interior speech
    pauses = []
    run = 0
    for idx, is_sil in enumerate(silent):
        if is_sil:
            run += 1
        else:
            if run >= 9 and idx > run:  # >= 180ms internal gap
                pauses.append(round(run * 0.02, 2))
            run = 0

    # Autocorrelation F0 estimation on voiced 40ms frames (80 Hz - 320 Hz human voice range)
    f0_vals: List[float] = []
    win = int(0.04 * sr)
    min_lag = int(sr / 320)
    max_lag = int(sr / 75)
    hann = np.hanning(win)
    for i in range(0, len(mono) - win, hop):
        seg = mono[i : i + win]
        if float(np.sqrt(np.mean(seg ** 2))) < thr * 1.5:
            continue
        seg_w = (seg - np.mean(seg)) * hann
        ac = np.correlate(seg_w, seg_w, mode="full")[win - 1 :]
        if ac[0] <= 1e-9:
            continue
        ac_norm = ac / ac[0]
        sl = ac_norm[min_lag : max_lag + 1]
        if len(sl) == 0:
            continue
        best = int(np.argmax(sl))
        if sl[best] > 0.45:
            f0_vals.append(float(sr / (min_lag + best)))

    # Spectral centroid (voiced brightness)
    spec = np.abs(np.fft.rfft(mono))
    freqs = np.fft.rfftfreq(len(mono), d=1.0 / sr)
    centroid = float(np.sum(freqs * spec) / (np.sum(spec) + 1e-9))

    return {
        "duration_sec": round(dur, 2),
        "rms_dbfs": round(float(20 * np.log10(rms)), 2),
        "peak_dbfs": round(float(20 * np.log10(peak)), 2),
        "silence_ratio_pct": round(silence_ratio * 100.0, 1),
        "internal_pauses_over_180ms": len(pauses),
        "pause_durations_sec": pauses,
        "median_f0_hz": round(float(np.median(f0_vals)), 1) if f0_vals else None,
        "f0_iqr_hz": round(float(np.percentile(f0_vals, 75) - np.percentile(f0_vals, 25)), 1) if len(f0_vals) >= 10 else None,
        "spectral_centroid_hz": round(centroid, 1),
    }


async def gen_edge_candidate(cand_id: str, voice: str, text: str, rate: str, pitch: str, label: str) -> Dict[str, Any]:
    raw_mp3 = OUT_DIR / f"{cand_id}.raw.mp3"
    out_wav = OUT_DIR / f"{cand_id}.wav"
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await comm.save(str(raw_mp3))
    master_to_48k_lufs15(raw_mp3, out_wav)
    if raw_mp3.exists():
        raw_mp3.unlink()
    metrics = measure_real_acoustics(out_wav)
    return {"id": cand_id, "engine": "edge_tts", "voice_id": voice, "label": label, "rate": rate, "pitch": pitch, "wav": str(out_wav), "metrics": metrics}


def gen_kokoro_candidate(cand_id: str, voice: str, text: str, speed: float, label: str) -> Optional[Dict[str, Any]]:
    if not (FACELESS_PY.exists() and KOKORO_MODEL.exists() and KOKORO_VOICES.exists()):
        return None
    raw_wav = OUT_DIR / f"{cand_id}.raw.wav"
    out_wav = OUT_DIR / f"{cand_id}.wav"
    code = (
        "import numpy as np; from scipy.io import wavfile; from kokoro_onnx import Kokoro; "
        f"k = Kokoro(r'{KOKORO_MODEL}', r'{KOKORO_VOICES}'); "
        f"s, sr = k.create({json.dumps(text, ensure_ascii=False)}, voice='{voice}', speed={speed}, lang='hi'); "
        "fl = np.asarray(s, dtype=np.float32); fl = fl / (np.max(np.abs(fl)) + 1e-8) * 0.92; "
        f"wavfile.write(r'{raw_wav}', sr, (fl * 32767.0).astype(np.int16))"
    )
    subprocess.run([str(FACELESS_PY), "-c", code], check=True)
    master_to_48k_lufs15(raw_wav, out_wav)
    if raw_wav.exists():
        raw_wav.unlink()
    metrics = measure_real_acoustics(out_wav)
    return {"id": cand_id, "engine": "kokoro_local", "voice_id": voice, "label": label, "speed": speed, "wav": str(out_wav), "metrics": metrics}


def compress_dead_pauses(src_wav: Path, dst_wav: Path, max_pause_sec: float = 0.22) -> None:
    """Zero Dollar City style connected speech cadence: trims artificial >0.4s neural TTS punctuation silences down to natural breath cadence."""
    sr, data = wavfile.read(str(src_wav))
    fl = data.astype(np.float32) / 32768.0
    mono = np.mean(np.abs(fl), axis=1) if fl.ndim == 2 else np.abs(fl)
    win = int(0.02 * sr)
    silent = np.array([np.mean(mono[i : i + win]) < 0.008 for i in range(0, len(mono), win)])

    chunks = []
    i = 0
    keep_frames = max(1, int(max_pause_sec / 0.02))
    while i < len(silent):
        if silent[i]:
            j = i
            while j < len(silent) and silent[j]:
                j += 1
            dur_frames = j - i
            take = min(dur_frames, keep_frames) if (i > 0 and j < len(silent)) else min(dur_frames, 3)
            s_idx = i * win
            e_idx = min(len(fl), (i + take) * win)
            chunks.append(fl[s_idx:e_idx])
            i = j
        else:
            j = i
            while j < len(silent) and not silent[j]:
                j += 1
            chunks.append(fl[i * win : min(len(fl), j * win)])
            i = j

    out = np.concatenate(chunks, axis=0)
    raw_tmp = dst_wav.with_name(dst_wav.stem + ".trim.wav")
    wavfile.write(str(raw_tmp), sr, (np.clip(out, -0.99, 0.99) * 32767.0).astype(np.int16))
    master_to_48k_lufs15(raw_tmp, dst_wav)
    if raw_tmp.exists():
        raw_tmp.unlink()


async def main():
    c01 = await gen_edge_candidate(
        "01_edge_madhur_conversational", "hi-IN-MadhurNeural", SCRIPT_HYBRID_DEVANAGARI,
        "+12%", "+0Hz", "Edge Hindi Male (Madhur, Hybrid Devanagari+English, Conversational +12%)"
    )
    # Build connected Zero-Dollar-City cadence candidate directly from Madhur +14% +2Hz with tight natural breath pauses!
    c02 = await gen_edge_candidate(
        "02_edge_madhur_energetic", "hi-IN-MadhurNeural", SCRIPT_HYBRID_DEVANAGARI,
        "+16%", "+2Hz", "Edge Hindi Male (Madhur, Fast Creator Energy +16%, +2Hz)"
    )
    c08_wav = OUT_DIR / "08_edge_madhur_connected_cadence.wav"
    compress_dead_pauses(Path(c02["wav"]), c08_wav, max_pause_sec=0.22)
    c08 = {
        "id": "08_edge_madhur_connected_cadence",
        "engine": "edge_tts + pause_comp",
        "voice_id": "hi-IN-MadhurNeural",
        "label": "Edge Hindi Male (Madhur +16% +2Hz with Zero-Dollar-City Connected Breath Pauses <=0.22s)",
        "rate": "+16%",
        "pitch": "+2Hz",
        "wav": str(c08_wav),
        "metrics": measure_real_acoustics(c08_wav),
    }

    candidates = [
        c01,
        c02,
        c08,
        await gen_edge_candidate(
            "03_edge_prabhat_hinglish", "en-IN-PrabhatNeural", SCRIPT_ROMAN_HINGLISH,
            "+12%", "+0Hz", "Edge Indian English Male (Prabhat, Pure Romanized Hinglish, +12%)"
        ),
        await gen_edge_candidate(
            "04_edge_andrew_multilingual", "en-US-AndrewMultilingualNeural", SCRIPT_HYBRID_DEVANAGARI,
            "+12%", "+0Hz", "Edge Multilingual Male (Zero Dollar City Storyteller Style, Hybrid, +12%)"
        ),
        await gen_edge_candidate(
            "05_edge_brian_multilingual", "en-US-BrianMultilingualNeural", SCRIPT_HYBRID_DEVANAGARI,
            "+12%", "+0Hz", "Edge Multilingual Male (Brian, Hybrid, +12%)"
        ),
    ]

    for cid, kv, lbl in [
        ("06_kokoro_hm_omega_local", "hm_omega", "Kokoro-82M Offline CPU Male (hm_omega, Devanagari Hindi, 1.08x)"),
        ("07_kokoro_hm_psi_local", "hm_psi", "Kokoro-82M Offline CPU Male (hm_psi, Devanagari Hindi, 1.08x)"),
    ]:
        res = gen_kokoro_candidate(cid, kv, SCRIPT_HYBRID_DEVANAGARI, 1.08, lbl)
        if res:
            candidates.append(res)

    summary = {
        "script_hybrid": SCRIPT_HYBRID_DEVANAGARI,
        "script_roman": SCRIPT_ROMAN_HINGLISH,
        "viraj_reference_found": False,
        "viraj_reference_note": "No 16.7s Viraj audio recording was found attached or stored on disk; pass path to references/viraj_reference.wav to measure.",
        "candidates": candidates,
    }
    meta_out = OUT_DIR / "audition_candidates_metrics.json"
    meta_out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated {len(candidates)} candidate auditions -> {meta_out}")
    for c in candidates:
        m = c["metrics"]
        print(f"  {c['id']:32s} | {m['duration_sec']:5.2f}s | F0={m['median_f0_hz']}Hz (IQR={m['f0_iqr_hz']}) | pauses={m['internal_pauses_over_180ms']} | sil={m['silence_ratio_pct']}%")


if __name__ == "__main__":
    asyncio.run(main())

