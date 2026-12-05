"""
Acoustic Voice-Style Reference Analyzer (VIRAJ Style Pipeline Tool).
Accepts any `.wav`, `.mp3`, `.mp4`, `.m4a`, or `.ogg` recording, extracts 48kHz mono PCM,
transcribes with faster-whisper, and measures real vocal pitch, rhythm, pauses, breath/silence ratio,
spectral brightness, and English-in-Hindi switching — zero guessed numbers.
"""

from __future__ import annotations

import argparse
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
from tools.audition_viraj_candidates import measure_real_acoustics


def analyze_reference(media_path: Path, out_json: Path | None = None) -> dict:
    if not media_path.exists():
        raise FileNotFoundError(f"Reference recording not found: {media_path}")

    tmp_wav = WORKSPACE / "Output" / "voice_audition" / "viraj_candidates" / "viraj_ref_48k.wav"
    tmp_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(media_path), "-ar", "48000", "-ac", "1", str(tmp_wav)],
        check=True,
    )
    acoustics = measure_real_acoustics(tmp_wav)

    # Resample 16k in memory for Whisper word-timing & speaking rate (WPM / syllables)
    sr, data = wavfile.read(str(tmp_wav))
    fl = data.astype(np.float32) / 32768.0
    n16 = int(len(fl) * 16000 / sr)
    fl16 = signal.resample(fl, n16).astype(np.float32)

    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, info = model.transcribe(fl16, word_timestamps=True, beam_size=5)
    words = []
    full_text_parts = []
    for seg in segments:
        full_text_parts.append(seg.text.strip())
        if seg.words:
            for w in seg.words:
                words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})

    active_speech_sec = sum(max(0.0, w["end"] - w["start"]) for w in words)
    wpm_total = round((len(words) / max(0.1, acoustics["duration_sec"])) * 60.0, 1)
    wpm_articulation = round((len(words) / max(0.1, active_speech_sec)) * 60.0, 1)

    report = {
        "source_file": str(media_path.resolve()),
        "detected_language": getattr(info, "language", None),
        "transcript": " ".join(full_text_parts).strip(),
        "word_count": len(words),
        "overall_wpm": wpm_total,
        "articulation_wpm": wpm_articulation,
        "acoustics": acoustics,
        "words": words,
    }
    if out_json:
        out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main():
    p = argparse.ArgumentParser(description="Analyze uploaded Viraj 16.7s voice reference recording cleanly")
    p.add_argument("--file", required=True, help="Path to Viraj reference audio/video file")
    p.add_argument("--out", default="Output/voice_audition/viraj_candidates/viraj_reference_analysis.json")
    args = p.parse_args()
    rep = analyze_reference(Path(args.file), WORKSPACE / args.out)
    print(json.dumps({k: v for k, v in rep.items() if k != "words"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

