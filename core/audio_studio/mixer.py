"""
4-Track Editable Audio Timeline & Broadcast Mixer for Roblox Brainrot & AI Video Studio.
Produces 4 independent editable stems (Narration, Music, Ambience, SFX) + ducked Broadcast Master (-14.0 LUFS).
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
from scipy import signal
from scipy.io import wavfile

from .config import AudioStudioSettings, STUDIO_ROOT

SR = 48000
ASSETS_AUDIO = STUDIO_ROOT / "assets" / "audio"


def _load_stereo_48k(path: Path) -> np.ndarray:
    if not path.exists():
        raise FileNotFoundError(f"Audio asset missing: {path}")
    sr, data = wavfile.read(str(path))
    if data.dtype == np.int16:
        fl = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        fl = data.astype(np.float32) / 2147483648.0
    else:
        fl = np.asarray(data, dtype=np.float32)
    if fl.ndim == 1:
        fl = np.column_stack((fl, fl))
    elif fl.shape[1] > 2:
        fl = fl[:, :2]
    if sr != SR:
        n_out = int(len(fl) * SR / sr)
        fl = np.column_stack((
            signal.resample(fl[:, 0], n_out),
            signal.resample(fl[:, 1], n_out),
        )).astype(np.float32)
    return fl


def _write_wav_safe(path: Path, arr: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(arr))) + 1e-8
    out = (arr / peak) * 0.96 if peak > 0.98 else arr
    wavfile.write(str(path), SR, (np.clip(out, -0.99, 0.99) * 32767.0).astype(np.int16))


def _resolve_asset(rel_or_abs: str, project_dir: Optional[Path] = None) -> Path:
    p = Path(rel_or_abs)
    if p.is_absolute() and p.exists():
        return p
    if project_dir:
        cand = project_dir / rel_or_abs
        if cand.exists():
            return cand
    cand2 = ASSETS_AUDIO / rel_or_abs
    if cand2.exists():
        return cand2
    cand3 = STUDIO_ROOT / rel_or_abs
    if cand3.exists():
        return cand3
    raise FileNotFoundError(f"Cannot resolve audio asset path: {rel_or_abs}")


def build_default_slow_city_timeline(
    scene_timeline: List[Dict[str, Any]],
    duration_sec: float = 60.0,
) -> Dict[str, Any]:
    """
    Build structured, editable 4-track audio timeline implementing Section 3B & 3D:
    - Scene 1: Playful/curious hook music, footsteps, watch notification, speed up
    - Scene 2: Comedic investigative groove, pole radar beep
    - Scene 3: Tension rising pulse -> FLASH + Challan alarm -> Slow-mo tiptoe comedy
    - Scene 4: Brief musical pause before accident -> Football roll + trip -> Cartoon slip -> Short funny musical accent -> Skateboard land
    - Scene 5: Escalating 150 BPM playful chase music + skateboard accel + wind rush + 3x radar/flash + Most Wanted
    - Scene 6: Whistle + chase sprint -> Kadak fined -> Slow-mo chase -> Brief dramatic pause -> Speed breaker launch -> Funny outro sting
    """
    s_map = {int(s["scene"]): s for s in scene_timeline}

    music_cues = [
        {
            "id": "m_scene1_hook",
            "scene": 1,
            "cue": "music/mystery/music_mystery_tiptoe_curious.wav",
            "mood": "Playful, curious, slightly mysterious hook",
            "start": 0.0,
            "duration": max(2.0, s_map[1]["scene_end"] - 0.10),
            "volume_db": -17.5,
            "fade_in": 0.35,
            "fade_out": 0.45,
            "gain_start": 1.0,
            "gain_end": 1.05,
        },
        {
            "id": "m_scene2_rules",
            "scene": 2,
            "cue": "music/comedy/music_comedy_pizzicato_groove.wav",
            "mood": "Light comedic investigative rhythm",
            "start": s_map[2]["scene_start"] - 0.15,
            "duration": (s_map[2]["scene_end"] - s_map[2]["scene_start"]) + 0.15,
            "volume_db": -18.5,
            "fade_in": 0.40,
            "fade_out": 0.35,
            "gain_start": 0.95,
            "gain_end": 1.0,
        },
        {
            "id": "m_scene3_tension",
            "scene": 3,
            "cue": "music/transitions/music_tension_pulse_beat.wav",
            "mood": "Rising speed-camera tension pulse leading to FLASH",
            "start": s_map[3]["scene_start"],
            "duration": 2.15,
            "volume_db": -17.5,
            "fade_in": 0.25,
            "fade_out": 0.20,
            "gain_start": 0.85,
            "gain_end": 1.25,
        },
        {
            "id": "m_scene3_slowmo",
            "scene": 3,
            "cue": "music/comedy/music_comedy_pizzicato_groove.wav",
            "mood": "Comedic relief / exaggerated slow-mo tiptoe acting",
            "start": 20.80,
            "duration": 6.45,  # Ends cleanly at 27.25s for musical pause BEFORE Scene 4 football!
            "volume_db": -19.5,
            "fade_in": 0.45,
            "fade_out": 0.35,
            "gain_start": 0.90,
            "gain_end": 0.80,
        },
        # Musical pause: 27.25s -> 28.40s (silence drops right before football enters!)
        {
            "id": "m_scene4_accent",
            "scene": 4,
            "cue": "music/transitions/music_comedy_accent_slip.wav",
            "mood": "Short funny musical accent on skateboard landing",
            "start": 33.25,
            "duration": 2.20,
            "volume_db": -15.5,
            "fade_in": 0.05,
            "fade_out": 0.35,
            "gain_start": 1.0,
            "gain_end": 1.0,
        },
        {
            "id": "m_scene5_chase",
            "scene": 5,
            "cue": "music/adventure/music_chase_escalating_150bpm.wav",
            "mood": "Fast-paced playful chase music increasing in energy",
            "start": 35.40,
            "duration": 11.10,
            "volume_db": -18.0,
            "fade_in": 0.35,
            "fade_out": 0.30,
            "gain_start": 0.78,
            "gain_end": 1.25,
        },
        {
            "id": "m_scene6_pursuit",
            "scene": 6,
            "cue": "music/comedy/music_comedy_adventure_score.wav",
            "mood": "Inspector chase + comedic chase turnaround",
            "start": 46.50,
            "duration": 9.35,  # Cuts out sharply at 55.85s for brief dramatic pause before Speed Breaker!
            "volume_db": -18.5,
            "fade_in": 0.25,
            "fade_out": 0.20,
            "gain_start": 1.05,
            "gain_end": 0.95,
        },
        # Dramatic Pause before speed breaker: 55.85s -> 57.65s!
        {
            "id": "m_scene6_sting",
            "scene": 6,
            "cue": "music/transitions/music_comedy_sting_outro.wav",
            "mood": "Funny musical ending sting after airborne punchline",
            "start": 58.05,
            "duration": 1.95,
            "volume_db": -14.5,
            "fade_in": 0.05,
            "fade_out": 0.35,
            "gain_start": 1.05,
            "gain_end": 1.0,
        },
    ]

    ambience_cues = [
        {
            "id": "amb_city_street",
            "cue": "ambience/city/ambience_city_street_clean.wav",
            "start": 0.0,
            "duration": duration_sec,
            "volume_db": -22.0,
            "fade_in": 0.6,
            "fade_out": 0.8,
        }
    ]

    sfx_events = [
        # Scene 1: Brisk walking, cloth rustle, smartwatch popup, speeding up
        {"scene": 1, "t": 0.45, "cue": "sfx/footsteps/footstep_pavement_walk_01.wav", "volume_db": -19.0, "pan": -0.1, "action": "Rohan pavement step 1"},
        {"scene": 1, "t": 1.05, "cue": "sfx/footsteps/footstep_pavement_walk_02.wav", "volume_db": -19.0, "pan": 0.1, "action": "Rohan pavement step 2"},
        {"scene": 1, "t": 1.65, "cue": "sfx/footsteps/footstep_pavement_walk_03.wav", "volume_db": -19.0, "pan": -0.1, "action": "Rohan pavement step 3"},
        {"scene": 1, "t": 2.25, "cue": "sfx/footsteps/footstep_pavement_walk_01.wav", "volume_db": -19.0, "pan": 0.1, "action": "Rohan pavement step 4"},
        {"scene": 1, "t": 3.20, "cue": "sfx/movement/clothing_rustle_fabric.wav", "volume_db": -17.0, "pan": 0.25, "action": "Jacket wrist-raise movement"},
        {"scene": 1, "t": 3.45, "cue": "sfx/ui/ui_tap_soft.wav", "volume_db": -14.0, "pan": 0.2, "action": "Smartwatch wake tap"},
        {"scene": 1, "t": 3.90, "cue": "sfx/ui/smartwatch_notification_toast.wav", "volume_db": -15.5, "pan": 0.2, "action": "Smartwatch late alert toast"},
        {"scene": 1, "t": 5.45, "cue": "sfx/footsteps/footstep_sprint_run_01.wav", "volume_db": -18.0, "pan": -0.1, "action": "Fast step"},
        {"scene": 1, "t": 5.85, "cue": "sfx/footsteps/footstep_sprint_run_02.wav", "volume_db": -18.0, "pan": 0.1, "action": "Fast step"},
        {"scene": 1, "t": 6.25, "cue": "sfx/footsteps/footstep_sprint_run_01.wav", "volume_db": -18.0, "pan": -0.1, "action": "Fast step"},
        {"scene": 1, "t": 6.65, "cue": "sfx/footsteps/footstep_sprint_run_02.wav", "volume_db": -18.0, "pan": 0.1, "action": "Fast step"},
        {"scene": 1, "t": 7.05, "cue": "sfx/footsteps/footstep_sprint_run_01.wav", "volume_db": -18.0, "pan": -0.1, "action": "Fast step"},

        # Scene 2: Camera sweep transition, steady stride, pole camera radar beep
        {"scene": 2, "t": 7.62, "cue": "sfx/movement/camera_whoosh_medium.wav", "volume_db": -18.0, "pan": 0.0, "action": "Transition whoosh to Scene 2"},
        {"scene": 2, "t": 8.20, "cue": "sfx/footsteps/footstep_pavement_walk_02.wav", "volume_db": -20.0, "pan": 0.0, "action": "Sidewalk step"},
        {"scene": 2, "t": 8.70, "cue": "sfx/footsteps/footstep_pavement_walk_03.wav", "volume_db": -20.0, "pan": 0.0, "action": "Sidewalk step"},
        {"scene": 2, "t": 9.20, "cue": "sfx/footsteps/footstep_pavement_walk_01.wav", "volume_db": -20.0, "pan": 0.0, "action": "Sidewalk step"},
        {"scene": 2, "t": 14.30, "cue": "sfx/city/radar_speed_beep.wav", "volume_db": -15.0, "pan": 0.35, "action": "Overhead pole radar beep tracking Rohan"},

        # Scene 3: Camera target lock, Flash shutter, ₹2,000 Challan buzz & coins, Jaw drop, Slow-mo tiptoe
        {"scene": 3, "t": 18.25, "cue": "sfx/city/radar_speed_beep.wav", "volume_db": -14.5, "pan": 0.3, "action": "Speed camera lock beep"},
        {"scene": 3, "t": 18.65, "cue": "sfx/city/camera_shutter_flash.wav", "volume_db": -8.5, "pan": 0.25, "action": "FLASH! Traffic camera capture"},
        {"scene": 3, "t": 19.35, "cue": "sfx/ui/ui_error_alert.wav", "volume_db": -14.0, "pan": 0.0, "action": "Challan HUD alert buzz"},
        {"scene": 3, "t": 20.15, "cue": "sfx/ui/cash_register_coin_ping.wav", "volume_db": -13.0, "pan": 0.0, "action": "2,000 Rupee challan chime"},
        {"scene": 3, "t": 22.10, "cue": "sfx/reactions/reaction_jaw_drop_wobble.wav", "volume_db": -14.0, "pan": -0.2, "action": "Kadak glare / Rohan comedic reaction"},
        {"scene": 3, "t": 24.20, "cue": "sfx/footsteps/footstep_tiptoe_slowmo.wav", "volume_db": -14.5, "pan": -0.15, "action": "Slow-mo acting tiptoe 1"},
        {"scene": 3, "t": 25.30, "cue": "sfx/comedy/comedy_cartoon_bubble_pop.wav", "volume_db": -16.5, "pan": 0.15, "action": "Slow-mo acting comedy pop 2"},
        {"scene": 3, "t": 26.40, "cue": "sfx/footsteps/footstep_tiptoe_slowmo.wav", "volume_db": -14.5, "pan": -0.15, "action": "Slow-mo acting tiptoe 3"},

        # Scene 4: Pause accent -> Football roll -> Trip bounce -> Cartoon slip -> Skate land & spin up
        {"scene": 4, "t": 27.35, "cue": "sfx/comedy/comedy_record_stop.wav", "volume_db": -17.0, "pan": 0.0, "action": "Brief comedic musical stop before football"},
        {"scene": 4, "t": 28.45, "cue": "sfx/comedy/football_roll.wav", "volume_db": -13.0, "pan": 0.35, "action": "Football rolls across sidewalk"},
        {"scene": 4, "t": 30.78, "cue": "sfx/comedy/football_bounce_trip.wav", "volume_db": -10.5, "pan": 0.0, "action": "Rohan trips on football"},
        {"scene": 4, "t": 31.02, "cue": "sfx/comedy/foot_slip_cartoon.wav", "volume_db": -12.5, "pan": 0.0, "action": "Cartoon slip whistle airborne"},
        {"scene": 4, "t": 31.25, "cue": "sfx/movement/clothing_rustle_fabric.wav", "volume_db": -15.0, "pan": 0.0, "action": "Mid-air arms flail cloth rustle"},
        {"scene": 4, "t": 33.40, "cue": "sfx/vehicles/skateboard_land_clack.wav", "volume_db": -9.5, "pan": 0.0, "action": "Lands onto skateboard deck"},
        {"scene": 4, "t": 33.85, "cue": "sfx/vehicles/skateboard_accel_whoosh.wav", "volume_db": -13.5, "pan": 0.0, "action": "Skateboard rolling spin-up"},

        # Scene 5: Wind rush + 3x Camera Beeps & Flashes + Dramatic Most Wanted Impact + Siren
        {"scene": 5, "t": 37.80, "cue": "sfx/movement/wind_rush_chase.wav", "volume_db": -17.5, "pan": 0.0, "action": "High speed downhill wind rush 1"},
        {"scene": 5, "t": 38.60, "cue": "sfx/city/radar_speed_beep.wav", "volume_db": -14.5, "pan": 0.3, "action": "Pole camera 2 lock beep"},
        {"scene": 5, "t": 38.90, "cue": "sfx/city/camera_shutter_flash.wav", "volume_db": -9.0, "pan": 0.3, "action": "Pole camera 2 FLASH"},
        {"scene": 5, "t": 40.70, "cue": "sfx/city/radar_speed_beep.wav", "volume_db": -14.5, "pan": 0.35, "action": "Pole camera 3 lock beep"},
        {"scene": 5, "t": 41.00, "cue": "sfx/city/camera_shutter_flash.wav", "volume_db": -9.0, "pan": 0.35, "action": "Pole camera 3 FLASH (POV cut)"},
        {"scene": 5, "t": 41.60, "cue": "sfx/movement/wind_rush_chase.wav", "volume_db": -16.0, "pan": 0.0, "action": "40+ KM/H aerodynamic wind rush"},
        {"scene": 5, "t": 42.30, "cue": "sfx/city/radar_speed_beep.wav", "volume_db": -14.5, "pan": 0.35, "action": "Pole camera 4 lock beep"},
        {"scene": 5, "t": 42.60, "cue": "sfx/city/camera_shutter_flash.wav", "volume_db": -9.0, "pan": 0.35, "action": "Pole camera 4 FLASH"},
        {"scene": 5, "t": 43.95, "cue": "sfx/suspense/dramatic_cinematic_impact.wav", "volume_db": -13.0, "pan": 0.0, "action": "MOST WANTED alert reveal hit"},
        {"scene": 5, "t": 44.30, "cue": "sfx/city/siren_whoop_short.wav", "volume_db": -16.5, "pan": 0.0, "action": "City alert siren chirp"},

        # Scene 6: Whistle -> Sprint Steps -> Kadak Camera Beep/Flash -> Slow-mo spring -> Speed Breaker Climax!
        {"scene": 6, "t": 46.42, "cue": "sfx/city/police_enforcement_whistle.wav", "volume_db": -16.0, "pan": 0.1, "action": "Inspector Kadak pursuit whistle"},
        {"scene": 6, "t": 47.25, "cue": "sfx/footsteps/footstep_sprint_run_01.wav", "volume_db": -15.5, "pan": 0.0, "action": "Kadak sprint step"},
        {"scene": 6, "t": 47.65, "cue": "sfx/footsteps/footstep_sprint_run_02.wav", "volume_db": -15.5, "pan": 0.0, "action": "Kadak sprint step"},
        {"scene": 6, "t": 48.05, "cue": "sfx/footsteps/footstep_sprint_run_01.wav", "volume_db": -15.5, "pan": 0.0, "action": "Kadak sprint step"},
        {"scene": 6, "t": 48.45, "cue": "sfx/footsteps/footstep_sprint_run_02.wav", "volume_db": -15.5, "pan": 0.0, "action": "Kadak sprint step"},
        {"scene": 6, "t": 48.95, "cue": "sfx/city/radar_speed_beep.wav", "volume_db": -14.5, "pan": 0.25, "action": "Camera detects Officer Kadak speed"},
        {"scene": 6, "t": 49.30, "cue": "sfx/city/camera_shutter_flash.wav", "volume_db": -9.5, "pan": 0.2, "action": "Kadak FLASHED by camera!"},
        {"scene": 6, "t": 49.75, "cue": "sfx/ui/ui_error_alert.wav", "volume_db": -14.5, "pan": 0.0, "action": "Kadak Challan HUD alert"},
        {"scene": 6, "t": 52.40, "cue": "sfx/comedy/comedy_cartoon_spring_boing.wav", "volume_db": -17.5, "pan": 0.25, "action": "Slow-mo chase comedic bounce 1"},
        {"scene": 6, "t": 53.70, "cue": "sfx/comedy/comedy_cartoon_spring_boing.wav", "volume_db": -17.5, "pan": 0.25, "action": "Slow-mo chase comedic bounce 2"},
        {"scene": 6, "t": 55.65, "cue": "sfx/comedy/comedy_record_stop.wav", "volume_db": -17.5, "pan": 0.0, "action": "Brief dramatic freeze before Speed Breaker"},
        {"scene": 6, "t": 56.85, "cue": "sfx/vehicles/speedbreaker_bump_launch.wav", "volume_db": -9.0, "pan": 0.0, "action": "Speed breaker bump impact + skateboard sky launch!"},
        {"scene": 6, "t": 57.15, "cue": "sfx/movement/wind_rush_chase.wav", "volume_db": -17.0, "pan": 0.0, "action": "Airborne vertical launch wind rush"},
        {"scene": 6, "t": 57.50, "cue": "sfx/comedy/comedy_cartoon_spring_boing.wav", "volume_db": -12.0, "pan": 0.0, "action": "Cartoon bounce over speed breaker"},
        {"scene": 6, "t": 58.60, "cue": "sfx/reactions/reaction_gasp_shock.wav", "volume_db": -14.0, "pan": 0.2, "action": "Comic shock gasp at peak hangtime"},
    ]

    return {
        "episode": "slow-city-ep1",
        "title": "IS CITY MEIN TEZ CHALNA ILLEGAL THA — AUR MAIN MOST WANTED BAN GAYA!",
        "duration_sec": duration_sec,
        "sample_rate": SR,
        "scenes": scene_timeline,
        "music_tracks": music_cues,
        "ambience_tracks": ambience_cues,
        "sfx_events": sfx_events,
    }


class AudioTimelineMixer:
    """Renders 4 independent stems + Broadcast Master from editable `audio_timeline.json`."""

    def __init__(self, timeline_data: Dict[str, Any], project_dir: Optional[Path] = None):
        self.tl = timeline_data
        self.project_dir = project_dir
        self.duration = float(timeline_data.get("duration_sec", 60.0))
        self.n_samples = int(round(self.duration * SR))

        self.track_narration = np.zeros((self.n_samples, 2), dtype=np.float32)
        self.track_music = np.zeros((self.n_samples, 2), dtype=np.float32)
        self.track_ambience = np.zeros((self.n_samples, 2), dtype=np.float32)
        self.track_sfx = np.zeros((self.n_samples, 2), dtype=np.float32)

    def place_narration_scenes(self, vo_meta: List[Dict[str, Any]], volume_offset_db: float = 0.0) -> None:
        gain = 10.0 ** (volume_offset_db / 20.0)
        vo_by_sc = {int(x["scene"]): x for x in vo_meta}
        for sc_cfg in self.tl.get("scenes", []):
            sc_num = int(sc_cfg["scene"])
            vo = vo_by_sc.get(sc_num)
            if not vo:
                continue
            wav_path = Path(vo["wav"])
            if not wav_path.is_absolute() and self.project_dir:
                wav_path = self.project_dir / wav_path
            data = _load_stereo_48k(wav_path) * gain
            # Gentle 75Hz highpass clean
            b, a = signal.butter(2, 75.0 / (SR / 2), "high")
            data[:, 0] = signal.lfilter(b, a, data[:, 0])
            data[:, 1] = signal.lfilter(b, a, data[:, 1])

            st = float(sc_cfg["vo_start"])
            idx = int(st * SR)
            copy_len = min(len(data), self.n_samples - idx)
            if copy_len > 0:
                self.track_narration[idx : idx + copy_len] += data[:copy_len]
                sc_cfg["vo_end"] = round(st + copy_len / float(SR), 3)

    def render_music_track(self, intensity: float = 1.0) -> None:
        if intensity <= 0.001:
            return
        for item in self.tl.get("music_tracks", []):
            path = _resolve_asset(item["cue"], self.project_dir)
            src = _load_stereo_48k(path)
            gain = (10.0 ** (float(item.get("volume_db", -18.0)) / 20.0)) * intensity
            s_idx = max(0, int(float(item["start"]) * SR))
            n_dur = int(float(item["duration"]) * SR)
            e_idx = min(self.n_samples, s_idx + n_dur)
            actual = e_idx - s_idx
            if actual <= 0:
                continue

            clip = np.zeros((actual, 2), dtype=np.float32)
            pos = 0
            while pos < actual:
                c = min(len(src), actual - pos)
                clip[pos : pos + c] += src[:c] * gain
                pos += c

            # Energy ramp inside cue (e.g., chase rising energy)
            g0 = float(item.get("gain_start", 1.0))
            g1 = float(item.get("gain_end", 1.0))
            if abs(g1 - g0) > 1e-3:
                clip *= np.linspace(g0, g1, actual)[:, None]

            fi = min(actual // 2, int(float(item.get("fade_in", 0.25)) * SR))
            fo = min(actual // 2, int(float(item.get("fade_out", 0.25)) * SR))
            if fi > 0:
                clip[:fi] *= np.linspace(0, 1, fi)[:, None]
            if fo > 0:
                clip[-fo:] *= np.linspace(1, 0, fo)[:, None]
            self.track_music[s_idx:e_idx] += clip

    def render_ambience_track(self, intensity: float = 1.0) -> None:
        if intensity <= 0.001:
            return
        for item in self.tl.get("ambience_tracks", []):
            path = _resolve_asset(item["cue"], self.project_dir)
            src = _load_stereo_48k(path)
            gain = (10.0 ** (float(item.get("volume_db", -22.0)) / 20.0)) * intensity
            s_idx = max(0, int(float(item.get("start", 0.0)) * SR))
            n_dur = int(float(item.get("duration", self.duration)) * SR)
            e_idx = min(self.n_samples, s_idx + n_dur)
            actual = e_idx - s_idx
            if actual <= 0:
                continue

            clip = np.zeros((actual, 2), dtype=np.float32)
            pos = 0
            while pos < actual:
                c = min(len(src), actual - pos)
                clip[pos : pos + c] += src[:c] * gain
                pos += c
            fi = min(actual // 2, int(float(item.get("fade_in", 0.5)) * SR))
            fo = min(actual // 2, int(float(item.get("fade_out", 0.5)) * SR))
            if fi > 0:
                clip[:fi] *= np.linspace(0, 1, fi)[:, None]
            if fo > 0:
                clip[-fo:] *= np.linspace(1, 0, fo)[:, None]
            self.track_ambience[s_idx:e_idx] += clip

    def render_sfx_track(self, intensity: float = 1.0) -> None:
        if intensity <= 0.001:
            return
        for ev in self.tl.get("sfx_events", []):
            path = _resolve_asset(ev["cue"], self.project_dir)
            src = _load_stereo_48k(path)
            gain = (10.0 ** (float(ev.get("volume_db", -14.0)) / 20.0)) * intensity
            s_idx = int(float(ev["t"]) * SR)
            if s_idx < 0 or s_idx >= self.n_samples:
                continue
            l = min(len(src), self.n_samples - s_idx)
            if l <= 0:
                continue
            clip = src[:l].copy() * gain
            pan = float(np.clip(ev.get("pan", 0.0), -1.0, 1.0))
            ang = (pan + 1.0) * (np.pi / 4.0)
            clip[:, 0] *= np.cos(ang)
            clip[:, 1] *= np.sin(ang)
            self.track_sfx[s_idx : s_idx + l] += clip

    def export_all_tracks_and_master(
        self,
        out_dir: Path,
        prefix: str,
        settings: AudioStudioSettings,
        target_lufs: float = -14.0,
    ) -> Dict[str, str]:
        out_dir.mkdir(parents=True, exist_ok=True)

        # Save all 4 independent tracks purely (for non-destructive re-editing!)
        p_narr = out_dir / f"{prefix}_narration.wav"
        p_music = out_dir / f"{prefix}_music.wav"
        p_amb = out_dir / f"{prefix}_ambience.wav"
        p_sfx = out_dir / f"{prefix}_sfx.wav"
        p_music_sfx = out_dir / f"{prefix}_music_sfx.wav"
        p_raw = out_dir / f"{prefix}_raw_master.tmp.wav"
        p_final = out_dir / f"{prefix}_final_audio.wav"

        _write_wav_safe(p_narr, self.track_narration)
        _write_wav_safe(p_music, self.track_music)
        _write_wav_safe(p_amb, self.track_ambience)
        _write_wav_safe(p_sfx, self.track_sfx)

        # Apply smooth sidechain ducking on Music & Ambience whenever Narration is active
        if settings.auto_ducking:
            narr_env = np.mean(np.abs(self.track_narration), axis=1)
            win = int(0.22 * SR)
            smooth_env = np.convolve(narr_env, np.ones(win, dtype=np.float32) / win, mode="same")
            duck_floor = 10.0 ** (float(settings.ducking_db) / 20.0)
            duck_curve = np.clip(1.0 - smooth_env * 3.0, duck_floor, 1.0)[:, None]
            amb_curve = np.clip(duck_curve + 0.15, duck_floor, 1.0)
            ducked_music = self.track_music * duck_curve
            ducked_amb = self.track_ambience * amb_curve
        else:
            ducked_music = self.track_music
            ducked_amb = self.track_ambience

        _write_wav_safe(p_music_sfx, ducked_music + self.track_sfx)

        raw_mix = self.track_narration + ducked_music + ducked_amb + self.track_sfx
        _write_wav_safe(p_raw, raw_mix)

        # Broadcast normalization (-14.0 LUFS, -1.0 dBTP true-peak cap)
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-i", str(p_raw),
                "-af", f"loudnorm=I={target_lufs}:LRA=7.0:TP=-1.0",
                "-ar", str(SR), "-ac", "2",
                str(p_final),
            ],
            check=True,
        )
        if p_raw.exists():
            p_raw.unlink()

        return {
            "narration": str(p_narr),
            "music": str(p_music),
            "ambience": str(p_amb),
            "sfx": str(p_sfx),
            "music_sfx": str(p_music_sfx),
            "final_mix": str(p_final),
        }

