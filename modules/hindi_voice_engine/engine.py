"""Natural Hindi Storytelling Voice Engine for Ai.duniya
A modular, production-grade text-to-speech engine optimized for Hindi mystery, thriller, and horror stories.
Supports:
1. Neural Storyteller (hi-IN-MadhurNeural / hi-IN-SwaraNeural) with fine-grained emotional prosody.
2. Lightweight Offline Kokoro-82M IndicVoice for 100% on-device CPU execution.
3. Automated FFmpeg Loudness Normalization (-15 LUFS / -1 dBTP) & Audio Quality Diagnostics.
"""
import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

MODULE_DIR = Path(__file__).parent.resolve()
DEFAULT_CONFIG = MODULE_DIR / "narrator_config.json"
INTERNAL_SR = 24000

class HindiVoiceEngine:
    def __init__(self, config_path=None):
        cfg_path = Path(config_path) if config_path else DEFAULT_CONFIG
        with open(cfg_path, "r", encoding="utf-8") as f:
            self.cfg = json.load(f)
        self.profiles = self.cfg.get("profiles", {})
        self.standards = self.cfg.get("audio_standards", {
            "target_lufs": -15.0,
            "max_true_peak_db": -1.0,
            "output_sample_rate": 48000
        })

    def _trim_silence(self, audio, sr, thr=0.015):
        idx = np.where(np.abs(audio) > thr * np.max(np.abs(audio)))[0]
        if not len(idx):
            return audio
        start = max(0, idx[0] - int(0.015 * sr))
        end = min(len(audio), idx[-1] + int(0.035 * sr))
        return audio[start:end]

    async def _render_neural_segment(self, text, voice_id, rate, pitch, tmp_path):
        import edge_tts
        mp3_path = tmp_path.with_suffix(".mp3")
        wav_path = tmp_path.with_suffix(".wav")
        comm = edge_tts.Communicate(text, voice_id, rate=rate, pitch=pitch)
        await comm.save(str(mp3_path))
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(mp3_path),
            "-ar", str(INTERNAL_SR),
            "-ac", "1",
            str(wav_path)
        ])
        sr, data = wavfile.read(str(wav_path))
        fl = data.astype(np.float32) / 32768.0
        return self._trim_silence(fl, sr)

    def _render_kokoro_segment(self, text, voice_id, speed):
        from kokoro_onnx import Kokoro
        kdir = Path(os.environ.get("FACELESS_HOME", Path.home() / ".faceless-shorts")) / "kokoro"
        k = Kokoro(str(kdir / "kokoro-v1.0.onnx"), str(kdir / "voices-v1.0.bin"))
        samples, sr = k.create(text, voice=voice_id, speed=speed, lang="hi")
        fl = np.asarray(samples, dtype=np.float32)
        return self._trim_silence(fl, sr)

    async def render_script(self, script_data, output_dir, profile_name=None):
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        tmp_dir = out_dir / "tmp_segments"
        tmp_dir.mkdir(parents=True, exist_ok=True)

        prof_name = profile_name or script_data.get("voice_profile") or self.cfg.get("default_profile", "hindi_thriller_male")
        if prof_name not in self.profiles:
            raise ValueError(f"Profile '{prof_name}' not found. Available: {list(self.profiles.keys())}")
        
        prof = self.profiles[prof_name]
        engine_type = prof.get("engine", "neural_storyteller")
        emotions_map = prof.get("emotions", {})

        print(f"\n[HindiVoiceEngine] Using Profile: '{prof['display_name']}' (Engine: {engine_type})")

        lines = script_data.get("lines", [])
        if not lines:
            raise ValueError("Script has no lines.")

        assembled_audio = []
        line_records = []
        lead_sec = script_data.get("lead", 0.3)
        assembled_audio.append(np.zeros(int(lead_sec * INTERNAL_SR), dtype=np.float32))
        curr_time = lead_sec

        for i, item in enumerate(lines):
            text = item.get("text", "")
            style = item.get("style", "calm_intrigue")
            emo = emotions_map.get(style, {})
            pause_sec = item.get("pause_after", emo.get("pause_after", 0.45))

            if engine_type == "neural_storyteller":
                rate = item.get("rate") or emo.get("rate") or prof.get("base_rate", "+0%")
                pitch = item.get("pitch") or emo.get("pitch") or prof.get("base_pitch", "+0Hz")
                seg_audio = await self._render_neural_segment(text, prof["voice_id"], rate, pitch, tmp_dir / f"seg_{i}")
            elif engine_type == "kokoro_indic":
                speed = item.get("speed") or emo.get("speed") or prof.get("base_speed", 1.0)
                seg_audio = self._render_kokoro_segment(text, prof["voice_id"], speed)
            else:
                raise ValueError(f"Unsupported engine type: {engine_type}")

            dur = len(seg_audio) / INTERNAL_SR
            start_t = curr_time
            end_t = start_t + dur

            assembled_audio.append(seg_audio)
            pause_audio = np.zeros(int(pause_sec * INTERNAL_SR), dtype=np.float32)
            assembled_audio.append(pause_audio)

            line_records.append({
                "i": i,
                "text": text,
                "style": style,
                "start": round(start_t, 3),
                "end": round(end_t, 3)
            })
            print(f"  Segment {i+1} [{style}]: {start_t:.2f}s -> {end_t:.2f}s ({dur:.2f}s) | {text[:38]}...")
            curr_time = end_t + pause_sec

        total_audio = np.concatenate(assembled_audio)
        peak = np.max(np.abs(total_audio))
        if peak > 0:
            total_audio = total_audio / peak * 0.95

        # Save raw WAV
        raw_wav = out_dir / "narration_raw.wav"
        int_data = (total_audio * 32767.0).astype(np.int16)
        wavfile.write(str(raw_wav), INTERNAL_SR, int_data)

        # Loudness normalize via FFmpeg
        final_wav = out_dir / "narration.wav"
        target_lufs = self.standards.get("target_lufs", -15.0)
        target_sr = self.standards.get("output_sample_rate", 48000)
        
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_wav),
            "-af", f"loudnorm=I={target_lufs}:LRA=9.0:TP=-1.0",
            "-ar", str(target_sr),
            str(final_wav)
        ])

        # Save lines.json
        lines_payload = {
            "duration": round(curr_time, 3),
            "profile": prof_name,
            "engine": engine_type,
            "lines": line_records
        }
        with open(out_dir / "lines.json", "w", encoding="utf-8") as f:
            json.dump(lines_payload, f, indent=2, ensure_ascii=False)

        # Run automated quality check
        diag = self.verify_audio(final_wav)
        print(f"\n[HindiVoiceEngine] Audio Quality Verification:")
        for k, v in diag.items():
            print(f"  {k}: {v}")

        return {
            "wav_path": str(final_wav),
            "lines_path": str(out_dir / "lines.json"),
            "diagnostics": diag
        }

    def verify_audio(self, wav_file):
        dur = float(subprocess.check_output([
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(wav_file)
        ]).strip())
        vol = subprocess.check_output([
            "ffmpeg", "-i", str(wav_file),
            "-af", "volumedetect",
            "-f", "null", "-"
        ], stderr=subprocess.STDOUT, text=True)

        mean_vol = -99.0
        max_vol = -99.0
        for line in vol.splitlines():
            if "mean_volume:" in line:
                mean_vol = float(line.split("mean_volume:")[1].replace("dB", "").strip())
            elif "max_volume:" in line:
                max_vol = float(line.split("max_volume:")[1].replace("dB", "").strip())

        passed = (mean_vol <= -13.0 and mean_vol >= -18.0) and (max_vol <= -0.5)

        return {
            "duration_seconds": dur,
            "mean_volume_db": mean_vol,
            "max_volume_db": max_vol,
            "status": "PASS (Standard Loudness)" if passed else "WARNING (Check Levels)"
        }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Natural Hindi Storytelling Voice Engine")
    parser.add_argument("--script", type=str, help="Path to script.json")
    parser.add_argument("--output", type=str, default="./data", help="Output directory")
    parser.add_argument("--profile", type=str, default="hindi_thriller_male", help="Voice profile name")
    args = parser.parse_args()

    engine = HindiVoiceEngine()
    if args.script:
        with open(args.script, "r", encoding="utf-8") as f:
            s_data = json.load(f)
        asyncio.run(engine.render_script(s_data, args.output, args.profile))
    else:
        print("HindiVoiceEngine CLI. Use --script <path> to generate narration.")

