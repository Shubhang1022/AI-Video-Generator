"""
Generate and verify the final short audition sample using the locked & refined Variation C preset
(`core/tts/profiles/roblox_brainrot_storyteller.json` + `core/audio_studio/`):
  - Clean phrasing (removes awkward mid-sentence comma hitches)
  - Warm-soft -3Hz chest foundation with selective subtle -1Hz lift on the surprise peak
  - Connected 0.18s routine breathing + 0.44s reveal pauses before FLASH & punchline
  - Warm-soft EQ & -15.0 LUFS mastering
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel
from scipy import signal
from scipy.io import wavfile

WORKSPACE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORKSPACE))

from core.audio_studio.config import AudioSettingsManager
from core.audio_studio.tts_providers import EdgeTTSProvider
from tools.audition_viraj_candidates import measure_real_acoustics

OUT_DIR = WORKSPACE / "Output" / "voice_audition" / "viraj_candidates"
SR = 48000


def main():
    mgr = AudioSettingsManager()
    st = mgr.load_settings()
    prov = EdgeTTSProvider()

    # Exact same story script refined per approval:
    # - ZERO awkward mid-sentence comma hitches ("तेज़ चलना crime", "आ गया speed breaker", "skateboard सीधा हवा में")
    # - 3 continuous breath passages allowing subtle energy contrast on the funny/surprising turn
    # - Selective 0.44s reveal pauses right before FLASH surprise and final punchline
    passages = [
        {
            "scene": 91,
            "edge_normalized_text": "सोचो अगर पैदल तेज़ चलना crime बन जाए! रोहन पाँच minute late था, तो जल्दी चलने लगा। पर भाई हर pole पे speed camera लगा था।",
            "rate": "+8%",
            "pitch": "-3Hz",
            "pause_after": 0.42,  # Meaningful reveal pause before speed camera flash beat!
        },
        {
            "scene": 92,
            "edge_normalized_text": "जैसे ही speed बढ़ी FLASH! सीधा दो हज़ार का challan! और भागते-भागते सामने आ गया speed breaker।",
            "rate": "+11%",
            "pitch": "-1Hz",  # Subtle lively surprise/comedy lift without shouting
            "pause_after": 0.45,  # Locked 0.40-0.48s dramatic pause right before punchline!
        },
        {
            "scene": 93,
            "edge_normalized_text": "और रोहन का skateboard सीधा हवा में!",
            "rate": "+8%",
            "pitch": "-3Hz",  # Warm grounded smiling finish
            "pause_after": 0.08,
        },
    ]

    cache_dir = OUT_DIR / "refined_cache"
    parts = []
    for idx, p_seg in enumerate(passages):
        w_out = OUT_DIR / f"refined_blk_{idx}.wav"
        prov.synthesize_segment(p_seg["scene"], p_seg, w_out, st, cache_dir=cache_dir, force_regen=True)
        sr, d = wavfile.read(str(w_out))
        fl = d.astype(np.float32) / 32768.0
        parts.append(fl)
        parts.append(np.zeros((int(round(p_seg["pause_after"] * sr)), 2), dtype=np.float32))
        w_out.unlink(missing_ok=True)

    comb_raw = OUT_DIR / "refined_comb.tmp.wav"
    final_wav = OUT_DIR / "12_viraj_c_refined_final_audition.wav"
    merged = np.concatenate(parts, axis=0)
    wavfile.write(str(comb_raw), SR, (np.clip(merged, -0.99, 0.99) * 32767.0).astype(np.int16))

    # Final clean pass -15.0 LUFS / -1.0 dBTP without double-applying EQ
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(comb_raw), "-af", "loudnorm=I=-15.0:TP=-1.0:LRA=7.0", "-ar", str(SR), "-ac", "2", str(final_wav)],
        check=True,
    )
    comb_raw.unlink(missing_ok=True)

    ac = measure_real_acoustics(final_wav)
    sr, fd = wavfile.read(str(final_wav))
    fl_m = np.mean(fd.astype(np.float32) / 32768.0, axis=1)
    fl16 = signal.resample(fl_m, int(len(fl_m) * 16000 / sr)).astype(np.float32)
    wm = WhisperModel("base", device="cpu", compute_type="int8")
    segs, _ = wm.transcribe(fl16, word_timestamps=True)
    ws = [w for s in segs for w in (s.words or [])]
    act = sum(max(0.0, w.end - w.start) for w in ws)
    ac["whisper_word_count"] = len(ws)
    ac["overall_wpm"] = round(len(ws) / max(0.1, ac["duration_sec"]) * 60.0, 1)
    ac["articulation_wpm"] = round(len(ws) / max(0.1, act) * 60.0, 1)

    rep_json = OUT_DIR / "viraj_c_refined_final_metrics.json"
    rep_json.write_text(json.dumps({"wav": str(final_wav), "passages": passages, "metrics": ac}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Final refined audition: {final_wav}")
    print(json.dumps(ac, indent=2))


if __name__ == "__main__":
    main()

