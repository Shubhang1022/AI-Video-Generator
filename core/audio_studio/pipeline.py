"""
12-Step Audio Production Workflow, Short A/V Preview Renderer, and Audio QC Validator.
Integrates cleanly with ElevenLabs API provider, Edge TTS local fallback, 4-track Mixer,
and faster-whisper Romanized Hinglish caption synchronization.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
from scipy.io import wavfile

from .captions import align_captions_from_vo
from .config import AudioSettingsManager, STUDIO_ROOT
from .hinglish import prepare_hinglish_segments
from .mixer import AudioTimelineMixer, build_default_slow_city_timeline
from .sfx_library import build_clean_sfx_and_music_library
from .tts_providers import EdgeTTSProvider, ElevenLabsProvider, ElevenLabsSFXProvider, get_provider

DEFAULT_SCRIPT_SCENES = [
    {
        "scene": 1,
        "slot_start": 0.35,
        "slot_max_end": 7.45,
        "viraj_rate": "+8%",
        "pitch": "-3Hz",
        "tts_text": "सोचो अगर पैदल तेज़ चलना crime बन जाए। रोहन पाँच minute late था, तो जल्दी चलने लगा।",
        "roman_text": "Socho agar paidal tez chalna crime ban jaye. Rohan paanch minute late tha, toh jaldi chalne laga.",
        "passages": [
            {"tts_text": "सोचो अगर पैदल तेज़ चलना crime बन जाए। रोहन पाँच minute late था, तो जल्दी चलने लगा।", "rate": "+8%", "pitch": "-3Hz", "pause_after": 0.0}
        ],
    },
    {
        "scene": 2,
        "slot_start": 7.90,
        "slot_max_end": 16.40,
        "viraj_rate": "+9%",
        "pitch": "-3Hz",
        "tts_text": "City rule था public streets और sidewalks पे pedestrians की limit सिर्फ two kilometer per hour. हर pole पे speed camera था।",
        "roman_text": "City rule tha—public streets aur sidewalks pe pedestrians ki limit sirf two kilometer per hour. Har pole pe speed camera tha.",
        "passages": [
            {"tts_text": "City rule था public streets और sidewalks पे pedestrians की limit सिर्फ two kilometer per hour. हर pole पे speed camera था।", "rate": "+9%", "pitch": "-3Hz", "pause_after": 0.0}
        ],
    },
    {
        "scene": 3,
        "slot_start": 16.90,
        "slot_max_end": 27.40,
        "viraj_rate": "+10%",
        "pitch": "-2Hz",
        "tts_text": "जैसे ही उसकी speed बढ़ी... FLASH! सीधा दो हज़ार का challan! Inspector Kadak ने घूरके देखा तो रोहन ने slow-motion acting शुरू कर दी।",
        "roman_text": "Jaise hi uski speed badhi—FLASH! Seedha do hazaar ka challan! Inspector Kadak ne ghoorke dekha, toh Rohan ne slow-motion acting shuru kar di.",
        "passages": [
            {"tts_text": "जैसे ही उसकी speed बढ़ी... FLASH! सीधा दो हज़ार का challan!", "rate": "+11%", "pitch": "-1Hz", "pause_after": 0.42},
            {"tts_text": "Inspector Kadak ने घूरके देखा तो रोहन ने slow-motion acting शुरू कर दी।", "rate": "+9%", "pitch": "-3Hz", "pause_after": 0.0}
        ],
    },
    {
        "scene": 4,
        "slot_start": 27.95,
        "slot_max_end": 36.00,
        "viraj_rate": "+9%",
        "pitch": "-2Hz",
        "tts_text": "पर अचानक एक football उसके पैरों के नीचे आ गई। Balance बिगड़ा... और रोहन सीधा एक skateboard पे जा गिरा।",
        "roman_text": "Par achanak ek football uske pairon ke neeche aa gayi. Balance bigda... aur Rohan seedha ek skateboard pe ja gira.",
        "passages": [
            {"tts_text": "पर अचानक एक football उसके पैरों के नीचे आ गई। Balance बिगड़ा।", "rate": "+9%", "pitch": "-2Hz", "pause_after": 0.44},
            {"tts_text": "और रोहन सीधा एक skateboard पे जा गिरा।", "rate": "+10%", "pitch": "-3Hz", "pause_after": 0.0}
        ],
    },
    {
        "scene": 5,
        "slot_start": 36.55,
        "slot_max_end": 46.30,
        "viraj_rate": "+10%",
        "pitch": "-2Hz",
        "tts_text": "Slope पे skateboard forty cross कर गया! Roadside cameras ने speed detect की FLASH, FLASH! और रोहन बन गया Most Wanted.",
        "roman_text": "Slope pe skateboard forty cross kar gaya! Roadside cameras ne speed detect ki—FLASH, FLASH! Aur Rohan ban gaya Most Wanted.",
        "passages": [
            {"tts_text": "Slope पे skateboard forty cross कर गया! Roadside cameras ने speed detect की FLASH, FLASH!", "rate": "+11%", "pitch": "-2Hz", "pause_after": 0.44},
            {"tts_text": "और रोहन बन गया Most Wanted.", "rate": "+9%", "pitch": "-3Hz", "pause_after": 0.0}
        ],
    },
    {
        "scene": 6,
        "slot_start": 46.95,
        "slot_max_end": 59.80,
        "viraj_rate": "+10%",
        "pitch": "-2Hz",
        "tts_text": "Inspector Kadak भी पीछे दौड़े पर camera ने उनका भी challan काट दिया! दोनों slow-motion में भाग रहे थे तभी सामने एक speed breaker आ गया। और भाई skateboard सीधा हवा में!",
        "roman_text": "Inspector Kadak bhi peeche daude, par camera ne unka bhi challan kaat diya! Dono slow-motion mein bhaag rahe the... tabhi saamne ek speed breaker aa gaya. Aur bhai, skateboard seedha hawa mein!",
        "passages": [
            {"tts_text": "Inspector Kadak भी पीछे दौड़े पर camera ने उनका भी challan काट दिया! दोनों slow-motion में भाग रहे थे तभी सामने एक speed breaker आ गया।", "rate": "+10%", "pitch": "-2Hz", "pause_after": 0.44},
            {"tts_text": "और भाई skateboard सीधा हवा में!", "rate": "+8%", "pitch": "-3Hz", "pause_after": 0.0}
        ],
    },
]

DEFAULT_SCENE_SCHEDULE = [
    {"scene": 1, "scene_start": 0.00, "scene_end": 7.60, "vo_start": 0.35},
    {"scene": 2, "scene_start": 7.60, "scene_end": 16.60, "vo_start": 7.90},
    {"scene": 3, "scene_start": 16.60, "scene_end": 27.60, "vo_start": 16.90},
    {"scene": 4, "scene_start": 27.60, "scene_end": 36.20, "vo_start": 27.95},
    {"scene": 5, "scene_start": 36.20, "scene_end": 46.50, "vo_start": 36.55},
    {"scene": 6, "scene_start": 46.50, "scene_end": 60.00, "vo_start": 46.95},
]


class AudioProductionPipeline:
    """Orchestrates the 12-step Audio Production Workflow cleanly on local CPU hardware."""

    def __init__(self, project_rel: str = "projects/slow-city-ep1", settings_mgr: Optional[AudioSettingsManager] = None):
        self.project_dir = STUDIO_ROOT / project_rel
        self.data_dir = self.project_dir / "data"
        self.vo_dir = self.data_dir / "vo"
        self.cache_dir = self.data_dir / "audio_cache"
        self.out_doc = STUDIO_ROOT / "Output" / "doc"
        self.out_videos = STUDIO_ROOT / "Output" / "videos"
        self.vo_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.out_doc.mkdir(parents=True, exist_ok=True)
        self.out_videos.mkdir(parents=True, exist_ok=True)
        self.settings_mgr = settings_mgr or AudioSettingsManager()

    def get_prepared_script(self) -> List[Dict[str, Any]]:
        script_file = self.data_dir / "script_scenes.json"
        if script_file.exists():
            raw = json.loads(script_file.read_text(encoding="utf-8"))
        else:
            raw = DEFAULT_SCRIPT_SCENES
            script_file.write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8")
        return prepare_hinglish_segments(raw)

    def save_script(self, scenes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        script_file = self.data_dir / "script_scenes.json"
        script_file.write_text(json.dumps(scenes, indent=2, ensure_ascii=False), encoding="utf-8")
        return prepare_hinglish_segments(scenes)

    def estimate_quota(self, force_regen: bool = False) -> Dict[str, Any]:
        settings = self.settings_mgr.load_settings()
        segments = self.get_prepared_script()
        prov = get_provider(self.settings_mgr, allow_fallback=True)
        return prov.estimate_quota(segments, settings, cache_dir=self.cache_dir / prov.provider_id, force_regen=force_regen)

    def generate_audition(self, text: Optional[str] = None) -> Dict[str, Any]:
        settings = self.settings_mgr.load_settings()
        prov = get_provider(self.settings_mgr, allow_fallback=True)
        sample = text or (
            "Arre bhai, socho agar paidal tez chalna crime ban jaye! Rohan paanch minute late tha..."
        )
        out_wav = self.vo_dir / f"audition_{prov.provider_id}.wav"
        res = prov.audition(sample, out_wav, settings, cache_dir=self.cache_dir / prov.provider_id)
        res["text"] = sample
        return res

    def generate_scene_vo(self, scene_num: int, force_regen: bool = False) -> Dict[str, Any]:
        settings = self.settings_mgr.load_settings()
        segments = self.get_prepared_script()
        seg = next((s for s in segments if s["scene"] == int(scene_num)), None)
        if not seg:
            raise ValueError(f"Scene {scene_num} not found in script.")
        prov = get_provider(self.settings_mgr, allow_fallback=True)
        out_wav = self.vo_dir / f"scene_{scene_num}.wav"

        passages = seg.get("passages") or []
        if passages and prov.provider_id == "edge_tts":
            chunks = []
            all_cached = True
            last_voice = settings.edge_voice_id
            for idx, p_blk in enumerate(passages):
                blk_wav = self.vo_dir / f"scene_{scene_num}_blk_{idx}.tmp.wav"
                sub_seg = {
                    "scene": scene_num,
                    "edge_normalized_text": p_blk["edge_normalized_text"],
                    "rate": p_blk["rate"],
                    "pitch": p_blk["pitch"],
                    "direction": seg["direction"],
                }
                sub_res = prov.synthesize_segment(
                    scene_num, sub_seg, blk_wav, settings,
                    cache_dir=self.cache_dir / prov.provider_id,
                    force_regen=force_regen,
                )
                all_cached = all_cached and bool(sub_res.get("cached"))
                last_voice = sub_res.get("voice_id", last_voice)
                sr_r, d_r = wavfile.read(str(blk_wav))
                fl = d_r.astype(np.float32) / 32768.0
                chunks.append(fl)
                pa = float(p_blk.get("pause_after", 0.0))
                if pa > 0.01:
                    chunks.append(np.zeros((int(round(pa * sr_r)), 2), dtype=np.float32))
                blk_wav.unlink(missing_ok=True)
            comb = self.vo_dir / f"scene_{scene_num}_comb.tmp.wav"
            wavfile.write(str(comb), 48000, (np.clip(np.concatenate(chunks, axis=0), -0.99, 0.99) * 32767.0).astype(np.int16))
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", str(comb), "-af", "loudnorm=I=-15.0:TP=-1.0:LRA=7.0", "-ar", "48000", "-ac", "2", str(out_wav)],
                check=True,
            )
            comb.unlink(missing_ok=True)
            dur = float(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(out_wav)],
                text=True,
            ).strip())
            res = {"duration": round(dur, 3), "provider": "edge_tts", "voice_id": last_voice, "cached": all_cached, "chars_spent": 0}
        else:
            res = prov.synthesize_segment(scene_num, seg, out_wav, settings, cache_dir=self.cache_dir / prov.provider_id, force_regen=force_regen)

        # Update vo_scenes_meta.json cleanly
        meta_path = self.vo_dir / "vo_scenes_meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else []
        by_sc = {int(x["scene"]): x for x in meta}
        max_slot = seg["slot_max_end"] - seg["slot_start"]
        by_sc[int(scene_num)] = {
            "scene": int(scene_num),
            "wav": str(out_wav),
            "duration": res["duration"],
            "slot_start": seg["slot_start"],
            "slot_end": round(seg["slot_start"] + res["duration"], 3),
            "slot_max_end": seg["slot_max_end"],
            "within_slot": res["duration"] <= max_slot,
            "roman_text": seg["roman_text"],
            "tts_text": seg["tts_text"],
            "provider": res["provider"],
            "voice_id": res["voice_id"],
            "cached": res["cached"],
            "chars_spent": res["chars_spent"],
        }
        updated = [by_sc[k] for k in sorted(by_sc.keys())]
        meta_path.write_text(json.dumps(updated, indent=2, ensure_ascii=False), encoding="utf-8")
        return by_sc[int(scene_num)]

    def generate_all_vo(self, force_regen: bool = False) -> Dict[str, Any]:
        # Pre-flight quota check so we never partially spend credits then fail halfway
        quota = self.estimate_quota(force_regen=force_regen)
        if not quota.get("within_quota", True):
            raise RuntimeError(
                f"Quota pre-check failed: requires {quota['uncached_characters']} uncached characters, "
                f"remaining is {quota.get('remaining_characters')}."
            )
        results = []
        for s in self.get_prepared_script():
            results.append(self.generate_scene_vo(s["scene"], force_regen=force_regen))
        return {"ok": True, "provider": quota["provider"], "scenes": results}

    def ensure_audio_library_and_timeline(self, overwrite_timeline: bool = False) -> Path:
        build_clean_sfx_and_music_library()
        tl_path = self.data_dir / "audio_timeline.json"
        if overwrite_timeline or not tl_path.exists():
            sc_sched_path = self.data_dir / "scene_timeline.json"
            if sc_sched_path.exists():
                sc_sched = json.loads(sc_sched_path.read_text(encoding="utf-8"))
            else:
                sc_sched = DEFAULT_SCENE_SCHEDULE
            tl = build_default_slow_city_timeline(sc_sched, duration_sec=60.0)
            tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
        return tl_path

    def mix_all_tracks(self, regenerate_timeline: bool = False) -> Dict[str, Any]:
        settings = self.settings_mgr.load_settings()
        tl_path = self.ensure_audio_library_and_timeline(overwrite_timeline=regenerate_timeline)
        tl = json.loads(tl_path.read_text(encoding="utf-8"))

        meta_path = self.vo_dir / "vo_scenes_meta.json"
        if not meta_path.exists():
            self.generate_all_vo(force_regen=False)
        vo_meta = json.loads(meta_path.read_text(encoding="utf-8"))

        mixer = AudioTimelineMixer(tl, project_dir=self.project_dir)
        mixer.place_narration_scenes(vo_meta, volume_offset_db=settings.narration_volume_db)
        mixer.render_music_track(intensity=settings.bgm_intensity)
        mixer.render_ambience_track(intensity=settings.ambience_intensity)
        mixer.render_sfx_track(intensity=settings.sfx_intensity)

        prefix = self.project_dir.name.replace("-", "_")
        stems = mixer.export_all_tracks_and_master(self.data_dir, prefix=prefix, settings=settings, target_lufs=-14.0)

        # Save updated scene_timeline.json & editable audio_timeline.json
        (self.data_dir / "scene_timeline.json").write_text(
            json.dumps(tl["scenes"], indent=2, ensure_ascii=False), encoding="utf-8"
        )
        tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")

        # Export Deliverables per Section 9 & AGENTS.md
        proj_audio = self.project_dir / f"{prefix}_final_audio.wav"
        shutil.copy2(stems["final_mix"], proj_audio)
        shutil.copy2(stems["final_mix"], self.out_doc / f"{prefix}_final_audio.wav")
        shutil.copy2(stems["narration"], self.out_doc / f"{prefix}_narration.wav")
        shutil.copy2(stems["music"], self.out_doc / f"{prefix}_music.wav")
        shutil.copy2(stems["ambience"], self.out_doc / f"{prefix}_ambience.wav")
        shutil.copy2(stems["sfx"], self.out_doc / f"{prefix}_sfx.wav")

        # Also copy individual tracks right in project deliverables root or data dir cleanly
        for k in ("narration", "music", "ambience", "sfx"):
            shutil.copy2(stems[k], self.project_dir / f"{prefix}_{k}.wav")

        return {
            "ok": True,
            "timeline": str(tl_path),
            "project_audio": str(proj_audio),
            "stems": stems,
            "scenes": tl["scenes"],
        }

    def sync_captions(self) -> Dict[str, Any]:
        sc_sched = json.loads((self.data_dir / "scene_timeline.json").read_text(encoding="utf-8"))
        vo_meta = json.loads((self.vo_dir / "vo_scenes_meta.json").read_text(encoding="utf-8"))
        prefix = self.project_dir.name.replace("-", "_")
        cap_json = self.data_dir / "captions.json"
        srt_proj = self.project_dir / f"{prefix}_final_captions.srt"
        srt_doc = self.out_doc / f"{prefix}_final_captions.srt"
        raw_whisper = self.data_dir / "whisper_alignment_raw.json"

        captions = align_captions_from_vo(sc_sched, vo_meta, cap_json, srt_proj, out_raw_whisper=raw_whisper)
        shutil.copy2(srt_proj, srt_doc)
        return {"ok": True, "count": len(captions), "srt": str(srt_proj), "captions_json": str(cap_json)}

    def run_qc_checks(self) -> Dict[str, Any]:
        """Measure actual signal metrics for Audio QC checklist (Section 7)."""
        prefix = self.project_dir.name.replace("-", "_")
        mix_path = self.project_dir / f"{prefix}_final_audio.wav"
        narr_path = self.data_dir / f"{prefix}_narration.wav"
        music_path = self.data_dir / f"{prefix}_music.wav"
        amb_path = self.data_dir / f"{prefix}_ambience.wav"
        sfx_path = self.data_dir / f"{prefix}_sfx.wav"

        checks: Dict[str, Any] = {"ok": True, "files_present": {}, "levels": {}, "warnings": []}
        for name, p in [("final_mix", mix_path), ("narration", narr_path), ("music", music_path), ("ambience", amb_path), ("sfx", sfx_path)]:
            exists = p.exists()
            checks["files_present"][name] = exists
            if not exists:
                checks["ok"] = False
                checks["warnings"].append(f"Missing stem: {name}")
                continue
            sr, data = wavfile.read(str(p))
            fl = data.astype(np.float32) / 32768.0
            rms = float(np.sqrt(np.mean(fl ** 2) + 1e-12))
            peak = float(np.max(np.abs(fl)) + 1e-12)
            checks["levels"][name] = {
                "duration_sec": round(len(fl) / sr, 3),
                "rms_dbfs": round(20 * np.log10(rms), 2),
                "peak_dbfs": round(20 * np.log10(peak), 2),
                "clipping": peak >= 0.995,
            }
            if peak >= 0.995:
                checks["warnings"].append(f"Clipping risk on {name}: peak {peak:.3f}")

        # Loudness via ffmpeg ebur128
        if mix_path.exists():
            proc = subprocess.run(
                ["ffmpeg", "-i", str(mix_path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                capture_output=True, text=True,
            )
            lufs_lines = [ln.strip() for ln in proc.stderr.splitlines() if ("I:" in ln or "LRA:" in ln)]
            checks["ebur128_summary"] = lufs_lines[-4:]

        # Check dialogue priority over music/ambience
        lv = checks["levels"]
        if "narration" in lv and "music" in lv:
            margin = lv["narration"]["rms_dbfs"] - lv["music"]["rms_dbfs"]
            checks["dialogue_over_music_db"] = round(margin, 2)
            if margin < 3.0:
                checks["warnings"].append(f"Dialogue-to-music margin low ({margin:.1f} dB)")

        return checks

    def render_short_av_preview(self, start_sec: float = 27.6, duration_sec: float = 9.0) -> Dict[str, Any]:
        """Step 11: Render short audio-visual test clip (e.g. Scene 4 football->slip->skate) using upgraded audio before full render!"""
        prefix = self.project_dir.name.replace("-", "_")
        audio_mix = self.project_dir / f"{prefix}_final_audio.wav"
        preview_out = self.project_dir / "review" / f"av_preview_{int(start_sec)}s.mp4"
        preview_out.parent.mkdir(parents=True, exist_ok=True)

        # If full video already exists, or segments exist, test slice via fastest path OR re-mux test slice cleanly;
        # even better: render frames of the test slice straight from episode.html + slice of upgraded 4-track audio!
        timeline = json.loads((self.data_dir / "scene_timeline.json").read_text(encoding="utf-8"))
        matching = [sc["scene"] for sc in timeline if sc["scene_end"] > start_sec and sc["scene_start"] < start_sec + duration_sec]
        seg_arg = ",".join(str(x) for x in (matching or [4]))
        render_script = self.project_dir / "tools" / "render_episode.mjs"
        # First render only the matching segment video cleanly via existing Chrome CDP renderer
        # Note: render_episode.mjs also creates the full MP4; for a standalone short A/V slice we slice seg + audio!
        seg_mp4 = self.project_dir / "renders" / f"seg_{matching[0]}.mp4"
        if not seg_mp4.exists():
            subprocess.run(["node", str(render_script), seg_arg], check=True)

        sc_info = next(sc for sc in timeline if sc["scene"] == matching[0])
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-i", str(seg_mp4),
                "-ss", str(sc_info["scene_start"]),
                "-t", str(round(sc_info["scene_end"] - sc_info["scene_start"], 3)),
                "-i", str(audio_mix),
                "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart",
                str(preview_out),
            ],
            check=True,
        )
        return {"ok": True, "preview_mp4": str(preview_out), "scene": matching[0], "start": sc_info["scene_start"], "end": sc_info["scene_end"]}

