"""Speech-driven Romanized Hinglish caption synchronization against generated narration audio."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
from faster_whisper import WhisperModel
from scipy import signal
from scipy.io import wavfile

# Balanced 20 Romanized Hinglish phrases for Slow City Ep 1 (never > 2 lines, mobile safe!)
SLOW_CITY_PHRASE_SPEC = [
    {"scene": 1, "phrases": [
        {"lines": ["Socho agar paidal", "tez chalna crime ban jaye."], "hl_yellow": ["tez", "chalna"], "hl_red": ["crime"]},
        {"lines": ["Rohan paanch minute late tha,", "toh jaldi chalne laga."], "hl_yellow": ["late", "tha,"], "hl_red": []},
    ]},
    {"scene": 2, "phrases": [
        {"lines": ["City rule tha—public streets", "aur sidewalks pe"], "hl_yellow": ["City", "rule"], "hl_red": []},
        {"lines": ["pedestrians ki limit sirf", "two kilometer per hour."], "hl_yellow": ["two", "kilometer", "per", "hour."], "hl_red": []},
        {"lines": ["Har pole pe", "speed camera tha."], "hl_yellow": ["speed", "camera"], "hl_red": []},
    ]},
    {"scene": 3, "phrases": [
        {"lines": ["Jaise hi uski", "speed badhi—FLASH!"], "hl_yellow": ["FLASH!"], "hl_red": []},
        {"lines": ["Seedha do hazaar", "ka challan!"], "hl_yellow": [], "hl_red": ["do", "hazaar", "ka", "challan!"]},
        {"lines": ["Inspector Kadak ne", "ghoorke dekha,"], "hl_yellow": ["Inspector", "Kadak"], "hl_red": []},
        {"lines": ["toh Rohan ne slow-motion", "acting shuru kar di."], "hl_yellow": ["slow-motion", "acting"], "hl_red": []},
    ]},
    {"scene": 4, "phrases": [
        {"lines": ["Par achanak ek football", "uske pairon ke neeche aa gayi."], "hl_yellow": ["football"], "hl_red": []},
        {"lines": ["Balance bigda..."], "hl_yellow": ["Balance", "bigda..."], "hl_red": []},
        {"lines": ["aur Rohan seedha ek", "skateboard pe ja gira!"], "hl_yellow": ["skateboard"], "hl_red": []},
    ]},
    {"scene": 5, "phrases": [
        {"lines": ["Slope pe skateboard", "forty cross kar gaya!"], "hl_yellow": ["forty", "cross"], "hl_red": []},
        {"lines": ["Roadside cameras ne speed", "detect ki—FLASH, FLASH!"], "hl_yellow": ["speed", "detect"], "hl_red": ["FLASH,", "FLASH!"]},
        {"lines": ["Aur Rohan ban gaya", "Most Wanted."], "hl_yellow": [], "hl_red": ["Most", "Wanted."]},
    ]},
    {"scene": 6, "phrases": [
        {"lines": ["Inspector Kadak bhi", "peeche daude,"], "hl_yellow": ["Kadak"], "hl_red": []},
        {"lines": ["par camera ne unka bhi", "challan kaat diya!"], "hl_yellow": [], "hl_red": ["challan", "kaat", "diya!"]},
        {"lines": ["Dono slow-motion mein", "bhaag rahe the..."], "hl_yellow": ["slow-motion"], "hl_red": []},
        {"lines": ["tabhi saamne ek", "speed breaker aa gaya."], "hl_yellow": ["speed", "breaker"], "hl_red": []},
        {"lines": ["Aur bhai, skateboard", "seedha hawa mein!"], "hl_yellow": [], "hl_red": ["seedha", "hawa", "mein!"]},
    ]},
]


def _wav_to_16k_mono(wav_path: Path) -> np.ndarray:
    sr, data = wavfile.read(str(wav_path))
    fl = data.astype(np.float32) / 32768.0
    if fl.ndim == 2:
        fl = np.mean(fl, axis=1)
    if sr != 16000:
        n16 = int(len(fl) * 16000 / sr)
        fl = signal.resample(fl, n16).astype(np.float32)
    return fl


def _format_srt_time(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms >= 1000:
        s += 1
        ms -= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _align_phrases_to_words(phrases: List[Dict[str, Any]], words: List[Dict[str, Any]], vo_start: float, fallback_dur: float) -> List[tuple]:
    """
    Universal pause-aware aligner:
    Detects natural speech silences (> 0.20s gaps) in the actual Whisper word stream so sentence/clause
    boundaries snap directly to spoken pauses regardless of TTS provider or language script!
    """
    if not words:
        weights = [max(1, len(re.findall(r"\S+", " ".join(p["lines"])))) for p in phrases]
        tot = sum(weights)
        out = []
        acc = 0
        for w in weights:
            t0 = vo_start + (acc / tot) * fallback_dur
            acc += w
            t1 = vo_start + (acc / tot) * fallback_dur
            out.append((t0, t1))
        return out

    n_p = len(phrases)
    n_w = len(words)
    if n_p == 1:
        return [(words[0]["start"], words[-1]["end"])]

    # Desired cumulative word fraction after each phrase boundary i (0..n_p-2)
    weights = [max(1, len(re.findall(r"\S+", " ".join(p["lines"])))) for p in phrases]
    tot = sum(weights)
    cum_fracs = []
    acc = 0
    for idx in range(n_p - 1):
        acc += weights[idx]
        ending = " ".join(phrases[idx]["lines"]).strip()
        strong_break = ending.endswith((".", "!", "?", "...", "—"))
        cum_fracs.append((acc / tot, strong_break))

    # Precompute inter-word gap durations
    gaps = [max(0.0, words[i + 1]["start"] - words[i]["end"]) for i in range(n_w - 1)]

    split_indices: List[int] = []  # last word index of phrase idx
    prev_end = -1
    for b_idx, (target_frac, strong_break) in enumerate(cum_fracs):
        approx_i = int(round(target_frac * (n_w - 1)))
        min_i = prev_end + 1
        max_i = max(min_i, (n_w - 1) - (n_p - 1 - b_idx))
        approx_i = max(min_i, min(max_i, approx_i))

        # Score candidates around expected position prioritizing genuine acoustic speech pauses!
        best_i = approx_i
        best_score = -1e9
        lo = max(min_i, approx_i - 4)
        hi = min(max_i, approx_i + 4)
        for cand in range(lo, hi + 1):
            gap = gaps[cand] if cand < len(gaps) else 0.0
            punct_bonus = 0.0
            cand_w = words[cand]["word"]
            if cand_w.endswith((".", "!", "?", ",")):
                punct_bonus = 0.35
            gap_weight = gap * (3.2 if strong_break else 1.5)
            dist_penalty = abs(cand - approx_i) * 0.14
            score = gap_weight + punct_bonus - dist_penalty
            if score > best_score:
                best_score = score
                best_i = cand

        split_indices.append(best_i)
        prev_end = best_i

    spans: List[tuple] = []
    start_w = 0
    for idx in range(n_p):
        end_w = split_indices[idx] if idx < len(split_indices) else (n_w - 1)
        start_w = min(start_w, n_w - 1)
        end_w = max(start_w, min(end_w, n_w - 1))
        spans.append((words[start_w]["start"], words[end_w]["end"]))
        start_w = end_w + 1
    return spans


def align_captions_from_vo(
    scene_timeline: List[Dict[str, Any]],
    vo_meta: List[Dict[str, Any]],
    out_captions_json: Path,
    out_srt: Path,
    out_raw_whisper: Optional[Path] = None,
    whisper_model_name: str = "base",
) -> List[Dict[str, Any]]:
    """
    Runs faster-whisper word-level transcription directly on generated per-scene WAV files
    and aligns Hinglish caption phrases cleanly to actual spoken breath boundaries.
    """
    model = WhisperModel(whisper_model_name, device="cpu", compute_type="int8")
    vo_by_scene = {int(x["scene"]): x for x in vo_meta}
    tl_by_scene = {int(x["scene"]): x for x in scene_timeline}
    phrase_by_scene = {int(x["scene"]): x["phrases"] for x in SLOW_CITY_PHRASE_SPEC}

    raw_dump: List[Dict[str, Any]] = []
    captions: List[Dict[str, Any]] = []

    for sc_num in sorted(tl_by_scene.keys()):
        sc_tl = tl_by_scene[sc_num]
        vo = vo_by_scene.get(sc_num)
        phrases = phrase_by_scene.get(sc_num, [])
        if not vo or not phrases:
            continue

        wav_path = Path(vo["wav"])
        audio_16k = _wav_to_16k_mono(wav_path)
        vo_start = float(sc_tl["vo_start"])

        segments, _info = model.transcribe(audio_16k, word_timestamps=True, beam_size=3)
        words: List[Dict[str, Any]] = []
        for seg in segments:
            if not seg.words:
                continue
            for w in seg.words:
                words.append({
                    "word": w.word.strip(),
                    "start": round(vo_start + float(w.start), 3),
                    "end": round(vo_start + float(w.end), 3),
                })

        raw_dump.append({"scene": sc_num, "vo_start": vo_start, "words": words})
        spans = _align_phrases_to_words(phrases, words, vo_start, float(vo.get("duration", 3.0)))

        for p, (s_t, e_t) in zip(phrases, spans):
            if captions and s_t < captions[-1]["end"] + 0.02:
                s_t = round(captions[-1]["end"] + 0.02, 3)
            captions.append({
                "scene": sc_num,
                "start": round(s_t, 3),
                "end": round(max(s_t + 0.25, e_t + 0.06), 3),
                "lines": p["lines"],
                "hl_yellow": p["hl_yellow"],
                "hl_red": p["hl_red"],
            })

    if out_raw_whisper:
        out_raw_whisper.parent.mkdir(parents=True, exist_ok=True)
        out_raw_whisper.write_text(json.dumps(raw_dump, indent=2, ensure_ascii=False), encoding="utf-8")

    out_captions_json.parent.mkdir(parents=True, exist_ok=True)
    out_captions_json.write_text(json.dumps(captions, indent=2, ensure_ascii=False), encoding="utf-8")

    out_srt.parent.mkdir(parents=True, exist_ok=True)
    with open(out_srt, "w", encoding="utf-8") as f:
        for i, c in enumerate(captions, 1):
            f.write(f"{i}\n{_format_srt_time(c['start'])} --> {_format_srt_time(c['end'])}\n" + "\n".join(c["lines"]) + "\n\n")

    return captions
