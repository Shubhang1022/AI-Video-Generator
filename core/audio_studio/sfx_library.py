"""
Reusable CC0 / Procedural Sound Effects, Clean City Ambience, and Scene-Reactive Music Builder.
Registers all generated assets into `assets/audio/manifests/audio_manifest.json` and `.csv`.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from scipy import signal
from scipy.io import wavfile

from .config import STUDIO_ROOT

SR = 48000
AUDIO_ROOT = STUDIO_ROOT / "assets" / "audio"
MANIFEST_JSON = AUDIO_ROOT / "manifests" / "audio_manifest.json"
MANIFEST_CSV = AUDIO_ROOT / "manifests" / "audio_manifest.csv"


def _save_stereo(rel_path: str, mono_or_stereo: np.ndarray, peak_norm: float = 0.88) -> float:
    out_path = AUDIO_ROOT / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    arr = np.asarray(mono_or_stereo, dtype=np.float32)
    if arr.ndim == 1:
        arr = np.column_stack((arr, arr))
    peak = float(np.max(np.abs(arr))) + 1e-8
    if peak_norm is not None:
        arr = (arr / peak) * peak_norm
    else:
        arr = np.clip(arr, -0.98, 0.98)
    wavfile.write(str(out_path), SR, (arr * 32767.0).astype(np.int16))
    return round(len(arr) / float(SR), 3)


def _midi_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def _marimba_note(midi: float, dur: float = 0.42, vel: float = 0.8) -> np.ndarray:
    f = _midi_hz(midi)
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    att = np.ones(n, dtype=np.float32)
    na = min(n, int(0.004 * SR))
    att[:na] = np.linspace(0, 1, na)
    fund = np.sin(2 * np.pi * f * t) * np.exp(-t * (4.2 + f * 0.003))
    over = 0.35 * np.sin(2 * np.pi * (f * 3.98) * t) * np.exp(-t * (14.0 + f * 0.006)) if f * 3.98 < SR / 2 else 0
    return (fund + over) * att * vel


def _pizz_bass_note(midi: float, dur: float = 0.55, vel: float = 0.85) -> np.ndarray:
    f = _midi_hz(midi)
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    att = np.ones(n, dtype=np.float32)
    na = min(n, int(0.006 * SR))
    att[:na] = np.linspace(0, 1, na)
    sig = (
        np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2)
        + 0.48 * np.sin(2 * np.pi * (f * 2) * t) * np.exp(-t * 5.0)
        + 0.20 * np.sin(2 * np.pi * (f * 3) * t) * np.exp(-t * 7.5)
    ) * att * vel
    b, a = signal.butter(2, 820.0 / (SR / 2), "low")
    return signal.lfilter(b, a, sig)


def _brass_comic_stab(midi: float, dur: float = 0.28, vel: float = 0.75) -> np.ndarray:
    f = _midi_hz(midi)
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.5
    sig = (
        0.55 * np.sin(2 * np.pi * f * t)
        + 0.32 * np.sin(2 * np.pi * (f * 2) * t)
        + 0.20 * np.sin(2 * np.pi * (f * 3) * t)
        + 0.12 * np.sin(2 * np.pi * (f * 4) * t)
    ) * env * np.exp(-t * 2.5) * vel
    b, a = signal.butter(2, 2200.0 / (SR / 2), "low")
    return signal.lfilter(b, a, sig)


def _woodblock_tick(high: bool = True, dur: float = 0.06) -> np.ndarray:
    f = 920.0 if high else 660.0
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * (f * 2.1) * t)) * np.exp(-t * 65.0) * 0.45


def _place(buf: np.ndarray, mono: np.ndarray, time_sec: float, pan: float = 0.0) -> None:
    s = int(time_sec * SR)
    if s >= len(buf) or s < 0:
        return
    l = min(len(mono), len(buf) - s)
    ang = (np.clip(pan, -1.0, 1.0) + 1.0) * (np.pi / 4.0)
    buf[s : s + l, 0] += mono[:l] * np.cos(ang)
    buf[s : s + l, 1] += mono[:l] * np.sin(ang)


def build_clean_sfx_and_music_library() -> List[Dict[str, Any]]:
    """Synthesizes complete clean 48kHz stereo SFX, clean city ambience, and dynamic music cues."""
    rng = np.random.default_rng(2026)
    new_assets: List[Dict[str, Any]] = []

    def add_record(name: str, rel: str, cat: str, sub: str, dur: float, usage: str):
        new_assets.append({
            "asset_name": name,
            "relative_path": rel,
            "full_path": f"assets/audio/{rel}",
            "category": cat,
            "subcategory": sub,
            "duration_sec": dur,
            "sample_rate": SR,
            "channels": 2,
            "source_url": "local://core/audio_studio/sfx_library",
            "creator": "AI Video Studio Procedural Foley & Score Engine",
            "license": "CC0 1.0 Universal",
            "attribution_required": False,
            "commercial_safe": True,
            "download_date": "2026-11-26",
            "intended_usage": usage,
        })

    # --- 1. CLEAN ENVIRONMENTAL CITY STREET AMBIENCE (zero harsh white-noise static) ---
    dur_amb = 20.0
    n_amb = int(dur_amb * SR)
    t_amb = np.linspace(0, dur_amb, n_amb, endpoint=False)
    # Very gentle warm low-passed air murmur (65-160 Hz subtle urban resonance)
    brown = np.cumsum(rng.standard_normal(n_amb).astype(np.float32))
    b_lp, a_lp = signal.butter(2, [45.0 / (SR / 2), 180.0 / (SR / 2)], "band")
    urban_hum = signal.lfilter(b_lp, a_lp, brown)
    urban_hum = (urban_hum / (np.max(np.abs(urban_hum)) + 1e-6)) * 0.08
    amb = np.column_stack((urban_hum, urban_hum * 0.96)).astype(np.float32)

    # Soft distant cars passing slowly (clean warm filtered low-frequency noise swell, zero tone/hiss)
    for ct, pan_dir in [(3.5, -1), (11.2, 1), (16.8, -1)]:
        dn = int(2.8 * SR)
        dt = np.linspace(0, 2.8, dn, endpoint=False)
        env = np.sin(np.pi * dt / 2.8) ** 2
        b_car, a_car = signal.butter(2, [45.0 / (SR / 2), 145.0 / (SR / 2)], "band")
        car_noise = signal.lfilter(b_car, a_car, rng.standard_normal(dn).astype(np.float32))
        rumble = (car_noise / (np.max(np.abs(car_noise)) + 1e-6)) * env * 0.065
        pan_curve = pan_dir * (1.0 - 2.0 * (np.arange(dn) / dn))
        ang = (np.clip(pan_curve, -1.0, 1.0) + 1.0) * (np.pi / 4.0)
        s0 = int(ct * SR)
        e0 = min(n_amb, s0 + dn)
        ll = e0 - s0
        if ll > 0:
            amb[s0:e0, 0] += rumble[:ll] * np.cos(ang[:ll])
            amb[s0:e0, 1] += rumble[:ll] * np.sin(ang[:ll])

    # Subtle distant friendly street chirps (low level so dialogue remains 100% unmasked)
    for bt, pan in [(1.4, -0.4), (5.8, 0.5), (9.6, -0.2), (14.4, 0.35), (18.5, -0.5)]:
        for rep in (0, 1):
            cn = int(0.08 * SR)
            ct_arr = np.linspace(0, 0.08, cn, endpoint=False)
            f0 = 2350 + rep * 260 + np.sin(ct_arr * 85.0) * 320.0
            chirp = np.sin(2 * np.pi * f0 * ct_arr) * np.sin(np.pi * ct_arr / 0.08) * 0.022
            _place(amb, chirp, bt + rep * 0.15, pan=pan)

    # Seamless crossfade loop ends
    xf = int(0.8 * SR)
    amb[:xf] *= np.linspace(0, 1, xf)[:, None]
    amb[-xf:] *= np.linspace(1, 0, xf)[:, None]
    d = _save_stereo("ambience/city/ambience_city_street_clean.wav", amb, peak_norm=0.45)
    add_record("ambience_city_street_clean", "ambience/city/ambience_city_street_clean.wav", "ambience", "city", d,
               "Clean daytime city street bed with distant traffic pass-bys and soft outdoor air (zero white static)")

    # --- 2. MISSING SCENE-SPECIFIC FOLEY & SFX ---
    # Slow-mo tiptoe footstep
    n = int(0.16 * SR)
    t = np.linspace(0, 0.16, n, endpoint=False)
    tiptoe = np.sin(2 * np.pi * (420 - t * 900) * t) * np.exp(-t * 32) * 0.5 + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 45) * 0.4
    d = _save_stereo("sfx/footsteps/footstep_tiptoe_slowmo.wav", tiptoe)
    add_record("footstep_tiptoe_slowmo", "sfx/footsteps/footstep_tiptoe_slowmo.wav", "sfx", "footsteps", d,
               "Playful comedic tiptoe step for slow-motion sneaking scenes")

    # Clothing rustle movement (warm midband rustle, smooth fade)
    n = int(0.42 * SR)
    t = np.linspace(0, 0.42, n, endpoint=False)
    b_cr, a_cr = signal.butter(2, [220.0 / (SR / 2), 1100.0 / (SR / 2)], "band")
    cr = signal.lfilter(b_cr, a_cr, rng.standard_normal(n).astype(np.float32))
    env_cr = np.sin(np.pi * t / 0.42) ** 1.4 * (0.6 + 0.4 * np.sin(2 * np.pi * 6.5 * t))
    d = _save_stereo("sfx/movement/clothing_rustle_fabric.wav", cr * env_cr)
    add_record("clothing_rustle_fabric", "sfx/movement/clothing_rustle_fabric.wav", "sfx", "movement", d,
               "Jacket / clothing movement swish during arm turns and fast gestures")

    # Camera Speed Detection Beep (radar beep-beep)
    rt = np.linspace(0, 0.34, int(0.34 * SR), endpoint=False)
    rb = np.zeros_like(rt)
    for st in (0.0, 0.15):
        m = (rt >= st) & (rt <= st + 0.095)
        lt = rt[m] - st
        rb[m] = (np.sin(2 * np.pi * 1980 * lt) + 0.25 * np.sin(2 * np.pi * 3960 * lt)) * np.sin(np.pi * lt / 0.095)
    d = _save_stereo("sfx/city/radar_speed_beep.wav", rb)
    add_record("radar_speed_beep", "sfx/city/radar_speed_beep.wav", "sfx", "city", d,
               "Digital pole speed-camera double target lock beep")

    # Camera Shutter + Flash
    ft = np.linspace(0, 0.38, int(0.38 * SR), endpoint=False)
    shutter = np.sin(2 * np.pi * 1450 * ft) * np.exp(-ft * 85) * 0.65
    mech2 = np.zeros_like(ft)
    m2 = ft >= 0.045
    mech2[m2] = np.sin(2 * np.pi * 980 * (ft[m2] - 0.045)) * np.exp(-(ft[m2] - 0.045) * 75) * 0.45
    flash_zap = np.sin(2 * np.pi * (3100 - ft * 4200) * ft) * np.exp(-ft * 24) * 0.38
    d = _save_stereo("sfx/city/camera_shutter_flash.wav", shutter + mech2 + flash_zap)
    add_record("camera_shutter_flash", "sfx/city/camera_shutter_flash.wav", "sfx", "city", d,
               "Traffic speed camera mechanical shutter click plus strobe flash pop")

    # Football rolling across pavement
    bt = np.linspace(0, 1.5, int(1.5 * SR), endpoint=False)
    roll = np.sin(2 * np.pi * 68 * bt) * (0.5 + 0.5 * np.sin(2 * np.pi * 8.0 * bt)) * np.sin(np.pi * bt / 1.5) * 0.55
    # Soft rubber seam taps
    for k in range(1, 7):
        imp_m = bt >= k * 0.21
        it = bt[imp_m] - k * 0.21
        roll[imp_m] += np.sin(2 * np.pi * 140 * it) * np.exp(-it * 34) * 0.28
    d = _save_stereo("sfx/comedy/football_roll.wav", roll)
    add_record("football_roll", "sfx/comedy/football_roll.wav", "sfx", "comedy", d,
               "Leather/rubber football rolling across sidewalk before character trip")

    # Football trip rubber bounce impact
    it = np.linspace(0, 0.36, int(0.36 * SR), endpoint=False)
    thump = np.sin(2 * np.pi * (165 - it * 110) * it) * np.exp(-it * 22) * 0.8 + np.sin(2 * np.pi * 340 * it) * np.exp(-it * 45) * 0.3
    d = _save_stereo("sfx/comedy/football_bounce_trip.wav", thump)
    add_record("football_bounce_trip", "sfx/comedy/football_bounce_trip.wav", "sfx", "comedy", d,
               "Comedic hollow football kick/trip bounce impact")

    # Foot slip cartoon slide whistle + comedic thwack
    st = np.linspace(0, 0.72, int(0.72 * SR), endpoint=False)
    slip = np.sin(2 * np.pi * (360 + 1450 * (st / 0.72) ** 1.25) * st) * np.sin(np.pi * st / 0.72) * 0.7
    d = _save_stereo("sfx/comedy/foot_slip_cartoon.wav", slip)
    add_record("foot_slip_cartoon", "sfx/comedy/foot_slip_cartoon.wav", "sfx", "comedy", d,
               "Rising cartoon slide whistle for dramatic mid-air foot slip")

    # Skateboard deck landing clack
    lt = np.linspace(0, 0.45, int(0.45 * SR), endpoint=False)
    sk_land = np.sin(2 * np.pi * 245 * lt) * np.exp(-lt * 42) * 0.75
    m2 = lt >= 0.085
    sk_land[m2] += np.sin(2 * np.pi * 320 * (lt[m2] - 0.085)) * np.exp(-(lt[m2] - 0.085) * 38) * 0.55
    d = _save_stereo("sfx/vehicles/skateboard_land_clack.wav", sk_land)
    add_record("skateboard_land_clack", "sfx/vehicles/skateboard_land_clack.wav", "sfx", "vehicles", d,
               "Wooden skateboard deck slam onto pavement wheels")

    # Skateboard rolling + acceleration hum & crack ticks
    wt = np.linspace(0, 10.5, int(10.5 * SR), endpoint=False)
    freq_w = 58 + 102 * np.clip(wt / 9.2, 0, 1)
    phase_w = 2 * np.pi * np.cumsum(freq_w) / SR
    wheels = (np.sin(phase_w) * 0.22 + np.sin(phase_w * 2.0) * 0.11) * (0.35 + 0.65 * np.clip(wt / 6.0, 0, 1))
    click_t = 0.2
    while click_t < 10.2:
        ci = int(click_t * SR)
        cl = int(0.025 * SR)
        if ci + cl < len(wheels):
            ct = np.linspace(0, 0.025, cl, endpoint=False)
            wheels[ci : ci + cl] += np.sin(2 * np.pi * 510 * ct) * np.exp(-ct * 165) * 0.28
        click_t += max(0.085, 0.34 - 0.255 * (click_t / 10.2))
    fw = int(0.35 * SR)
    wheels[:fw] *= np.linspace(0, 1, fw)
    wheels[-fw:] *= np.linspace(1, 0, fw)
    d = _save_stereo("sfx/vehicles/skateboard_accel_whoosh.wav", wheels)
    add_record("skateboard_accel_whoosh", "sfx/vehicles/skateboard_accel_whoosh.wav", "sfx", "vehicles", d,
               "Skateboard bearings rumble and accelerating sidewalk seam clicks")

    # Smooth Wind Rush for High-Speed Chase (warm bandpass sweep, zero harsh fuzz)
    n_wr = int(2.4 * SR)
    t_wr = np.linspace(0, 2.4, n_wr, endpoint=False)
    pink = signal.lfilter([0.0499, -0.0959, 0.0506, -0.0044], [1.0, -2.4949, 2.0172, -0.5221], rng.standard_normal(n_wr).astype(np.float32))
    b_wr, a_wr = signal.butter(2, [140.0 / (SR / 2), 620.0 / (SR / 2)], "band")
    wind = signal.lfilter(b_wr, a_wr, pink)
    wind_env = np.sin(np.pi * t_wr / 2.4) ** 1.3 * (0.6 + 0.4 * np.sin(2 * np.pi * 1.4 * t_wr))
    # Stereo sweeping airflow
    wind_st = np.column_stack((wind * wind_env, wind * wind_env * (0.85 + 0.15 * np.cos(t_wr * 3.0))))
    d = _save_stereo("sfx/movement/wind_rush_chase.wav", wind_st)
    add_record("wind_rush_chase", "sfx/movement/wind_rush_chase.wav", "sfx", "movement", d,
               "Warm aerodynamic wind rush during high-speed downhill skateboard chase")

    # Brief Police Siren Whoop
    spt = np.linspace(0, 1.35, int(1.35 * SR), endpoint=False)
    s_freq = 670 + 250 * np.sin(2 * np.pi * 2.5 * spt)
    siren = np.sin(2 * np.pi * np.cumsum(s_freq) / SR) * np.sin(np.pi * spt / 1.35) * 0.55
    d = _save_stereo("sfx/city/siren_whoop_short.wav", siren)
    add_record("siren_whoop_short", "sfx/city/siren_whoop_short.wav", "sfx", "city", d,
               "Short playful police siren chirp when Most Wanted alert triggers")

    # Speed Breaker Bump Impact + Cartoon Launch Slide
    sbt = np.linspace(0, 1.45, int(1.45 * SR), endpoint=False)
    bump = np.sin(2 * np.pi * 105 * sbt) * np.exp(-sbt * 20) * 0.80 + np.sin(2 * np.pi * 220 * sbt) * np.exp(-sbt * 32) * 0.45
    launch_slide = np.sin(2 * np.pi * (280 + 1950 * np.clip(sbt / 1.05, 0, 1)) * sbt) * np.exp(-sbt * 2.1) * 0.42
    d = _save_stereo("sfx/vehicles/speedbreaker_bump_launch.wav", bump + launch_slide)
    add_record("speedbreaker_bump_launch", "sfx/vehicles/speedbreaker_bump_launch.wav", "sfx", "vehicles", d,
               "Skateboard heavy impact on speed breaker followed by comedic skyward launch whistle")

    # Comedy Record/Tape Stop before accident or pause beat
    rt_s = np.linspace(0, 0.35, int(0.35 * SR), endpoint=False)
    rec = np.sin(2 * np.pi * (480 * np.exp(-rt_s * 7.0)) * rt_s) * np.sin(np.pi * rt_s / 0.35) * 0.65
    d = _save_stereo("sfx/comedy/comedy_record_stop.wav", rec)
    add_record("comedy_record_stop", "sfx/comedy/comedy_record_stop.wav", "sfx", "comedy", d,
               "Short playful downward pitch-stop sound right before a comedic pause")

    # --- 3. SCENE-REACTIVE STORYTELLING MUSIC CUES (Section 3B) ---
    # A. Scene 3 Tension Pulse (builds tension pulse cleanly over 10s toward speed camera climax)
    dur_tp = 10.0
    tp_buf = np.zeros((int(dur_tp * SR), 2), dtype=np.float32)
    beat = 0.25  # 120 BPM 8th-note pulse escalating
    t_b = 0.0
    notes_min = [45, 45, 48, 45, 50, 45, 52, 51]  # A2-C3-D3-E3 sneaking suspense bassline
    step = 0
    while t_b < dur_tp - 0.3:
        ramp = 0.45 + 0.55 * (t_b / dur_tp)
        m_bass = notes_min[step % len(notes_min)]
        _place(tp_buf, _pizz_bass_note(m_bass, 0.30, 0.55 * ramp), t_b, pan=-0.12)
        if step % 2 == 0:
            _place(tp_buf, _woodblock_tick(high=(step % 4 == 0)), t_b, pan=0.25)
        if step % 4 == 3:
            _place(tp_buf, _marimba_note(m_bass + 24 + (step // 4) % 4, 0.22, 0.42 * ramp), t_b, pan=0.18)
        t_b += beat
        step += 1
    d = _save_stereo("music/transitions/music_tension_pulse_beat.wav", tp_buf)
    add_record("music_tension_pulse_beat", "music/transitions/music_tension_pulse_beat.wav", "music", "transitions", d,
               "Subtle rising pizzicato + woodblock tension pulse for speed camera detection scenes")

    # B. Scene 4 Short Funny Musical Accent (comedic slip stumble + bouncy response!)
    acc_buf = np.zeros((int(2.2 * SR), 2), dtype=np.float32)
    for dt_n, m_n, p in [(0.0, 67, -0.2), (0.14, 64, 0.1), (0.28, 60, -0.1), (0.48, 55, 0.0), (0.72, 60, 0.25), (0.95, 67, -0.25)]:
        _place(acc_buf, _marimba_note(m_n, 0.28, 0.70), dt_n, pan=p)
    _place(acc_buf, _brass_comic_stab(48, 0.40, 0.65), 0.48, pan=0.0)
    d = _save_stereo("music/transitions/music_comedy_accent_slip.wav", acc_buf)
    add_record("music_comedy_accent_slip", "music/transitions/music_comedy_accent_slip.wav", "music", "transitions", d,
               "Short playful funny musical accent after slip/landing comedy gag")

    # C. Scene 5 Fast-Paced Playful Chase Music (150 BPM rising energy!)
    dur_ch = 12.0
    ch_buf = np.zeros((int(dur_ch * SR), 2), dtype=np.float32)
    step_dt = 0.20  # 150 BPM eighth-notes
    arp = [60, 64, 67, 72, 67, 64, 62, 67]  # C major upbeat bouncing chase pattern
    bass_pat = [48, 55, 53, 55, 48, 55, 50, 55]
    t_c = 0.0
    s_i = 0
    while t_c < dur_ch - 0.2:
        energy = 0.62 + 0.38 * (t_c / dur_ch)
        _place(ch_buf, _marimba_note(arp[s_i % len(arp)] + (12 if t_c > 7.5 and s_i % 2 == 0 else 0), 0.24, 0.50 * energy), t_c, pan=0.22 if s_i % 2 else -0.22)
        if s_i % 2 == 0:
            _place(ch_buf, _pizz_bass_note(bass_pat[(s_i // 2) % len(bass_pat)], 0.32, 0.72 * energy), t_c, pan=0.0)
            _place(ch_buf, _woodblock_tick(high=(s_i % 4 == 0)), t_c + 0.10, pan=-0.15)
        if s_i % 8 == 0 and t_c > 4.0:
            _place(ch_buf, _brass_comic_stab(60, 0.24, 0.50 * energy), t_c, pan=0.0)
        t_c += step_dt
        s_i += 1
    d = _save_stereo("music/adventure/music_chase_escalating_150bpm.wav", ch_buf)
    add_record("music_chase_escalating_150bpm", "music/adventure/music_chase_escalating_150bpm.wav", "music", "adventure", d,
               "Fast-paced 150 BPM playful escalating chase groove for high-speed skateboard sequence")

    # D. Scene 6 Funny Ending Musical Sting (classic punchline cadence!)
    st_buf = np.zeros((int(2.4 * SR), 2), dtype=np.float32)
    # Ba-dum-ta-DA! Playful ending comic chord hit
    for dt_s, midi_s, pan_s in [(0.0, 60, -0.2), (0.16, 62, 0.2), (0.32, 64, -0.15), (0.52, 72, 0.0), (0.68, 67, 0.1), (0.88, 72, 0.0)]:
        _place(st_buf, _marimba_note(midi_s, 0.38 if dt_s < 0.8 else 0.9, 0.78), dt_s, pan=pan_s)
    _place(st_buf, _brass_comic_stab(48, 0.65, 0.72), 0.88, pan=0.0)
    _place(st_buf, _brass_comic_stab(60, 0.65, 0.55), 0.88, pan=0.25)
    d = _save_stereo("music/transitions/music_comedy_sting_outro.wav", st_buf)
    add_record("music_comedy_sting_outro", "music/transitions/music_comedy_sting_outro.wav",
               "music", "transitions", d,
               "Upbeat comedic finale musical sting after climax punchline")

    # Merge cleanly into existing audio_manifest.json & CSV without losing existing assets
    existing = {"version": "1.1.0", "library_name": "Ai.duniya Professional Audio Library", "assets": []}
    if MANIFEST_JSON.exists():
        existing = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    by_name = {a["asset_name"]: a for a in existing.get("assets", [])}
    for a in new_assets:
        by_name[a["asset_name"]] = a
    merged = list(by_name.values())
    existing["version"] = "1.1.0"
    existing["last_updated"] = "2026-11-26"
    existing["total_assets"] = len(merged)
    existing["assets"] = merged
    MANIFEST_JSON.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")

    if merged:
        keys = list(merged[0].keys())
        with open(MANIFEST_CSV, "w", newline="", encoding="utf-8") as cf:
            writer = csv.DictWriter(cf, fieldnames=keys)
            writer.writeheader()
            writer.writerows(merged)

    return new_assets


def get_library_catalog() -> Dict[str, Any]:
    if not MANIFEST_JSON.exists():
        build_clean_sfx_and_music_library()
    data = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    by_cat: Dict[str, List[Dict[str, Any]]] = {}
    for a in data.get("assets", []):
        c = f"{a['category']}/{a['subcategory']}"
        by_cat.setdefault(c, []).append(a)
    return {
        "version": data.get("version"),
        "total_assets": data.get("total_assets"),
        "categories": by_cat,
    }


if __name__ == "__main__":
    created = build_clean_sfx_and_music_library()
    print(f"Built & registered {len(created)} clean audio assets in {MANIFEST_JSON}")
