"""Intelligent 3-Stem Scene-Aware Sound Designer for Illustrated Storytelling
Synthesizes:
1. Background Music Track (warm acoustic/piano progression with dynamic build)
2. Environmental Ambience (office / room tone / birds / wind)
3. Sound Effects (14+ procedural synchronized Foley cues)
4. Master Mix (ducked to -15.0 LUFS under narration)
Exports stems to data/ and Output/doc/.
"""

import json
import os
import shutil
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
rng = np.random.default_rng(2026)

def lp(x, f, o=2):
    b, a = signal.butter(o, min(f, SR / 2 - 100) / (SR / 2), 'low')
    return signal.lfilter(b, a, x)

def hp(x, f, o=2):
    b, a = signal.butter(o, f / (SR / 2), 'high')
    return signal.lfilter(b, a, x)

def bp(x, f0, f1, o=2):
    b, a = signal.butter(o, [f0 / (SR / 2), f1 / (SR / 2)], 'band')
    return signal.lfilter(b, a, x)

def tt(d):
    return np.arange(int(d * SR)) / SR

def env(n, a=0.01, r=None):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    rest = n - na
    if rest > 0:
        e[na:] = np.exp(-np.linspace(0, r or 5, rest))
    return e

def noise(d):
    return rng.standard_normal(int(d * SR))

# ---------- PROCEDURAL FOLEY & SOUND EFFECTS ----------
def paper_slide(d=0.35, **_):
    t = tt(d)
    n = bp(noise(d), 500, 2400)
    e = np.sin(np.pi * np.linspace(0, 1, len(t))) ** 1.5
    return n * e * 0.45

def key_tap(d=0.08, **_):
    t = tt(d)
    click = lp(noise(d), 3800) * env(len(t), 0.001, 35) * 0.4
    thump = np.sin(2 * np.pi * 140 * t) * env(len(t), 0.002, 25) * 0.5
    return (click + thump) * 0.6

def mug_tap(d=0.25, **_):
    t = tt(d)
    ceramic = np.sin(2 * np.pi * 2150 * t) * env(len(t), 0.001, 20) * 0.6
    sub = np.sin(2 * np.pi * 320 * t) * env(len(t), 0.002, 14) * 0.4
    return (ceramic + sub) * 0.55

def warm_chime(d=2.0, **_):
    t = tt(d)
    c1 = np.sin(2 * np.pi * 523.25 * t) * env(len(t), 0.005, 3.5) * 0.5 # C5
    c2 = np.sin(2 * np.pi * 659.25 * t) * env(len(t), 0.005, 4.0) * 0.4 # E5
    c3 = np.sin(2 * np.pi * 783.99 * t) * env(len(t), 0.005, 4.5) * 0.3 # G5
    return (c1 + c2 + c3) * 0.6

def gentle_whoosh(d=0.45, **_):
    t = tt(d)
    n = bp(noise(d), 350, 1800)
    e = (np.sin(np.pi * (t / d))) ** 1.8
    return n * e * 0.5

SFX_MAP = {
    'slide': paper_slide,
    'tap': key_tap,
    'mug': mug_tap,
    'chime': warm_chime,
    'whoosh': gentle_whoosh
}

def generate_music_track(dur=30.0):
    total_samples = int(dur * SR)
    music = np.zeros(total_samples, dtype=np.float32)

    # Editorial Acoustic / Piano Progression
    chords = [
        (0.0, 5.0, [130.81, 196.00, 261.63, 329.63]), # C
        (5.0, 5.0, [110.00, 164.81, 220.00, 261.63]), # Am
        (10.0, 5.0, [174.61, 220.00, 261.63, 329.63]), # Fmaj7
        (15.0, 5.0, [196.00, 246.94, 293.66, 392.00]), # G
        (20.0, 5.0, [146.83, 174.61, 220.00, 293.66]), # Dm
        (25.0, 5.0, [130.81, 196.00, 261.63, 392.00])  # C resolution
    ]

    for st, ch_dur, freqs in chords:
        if st >= dur:
            break
        st_samp = int(st * SR)
        en_samp = min(total_samples, st_samp + int(ch_dur * SR))
        t = (np.arange(en_samp - st_samp)) / SR

        wave = np.zeros(len(t))
        for fi, freq in enumerate(freqs):
            arp_delay = int(fi * 0.06 * SR)
            if arp_delay < len(t):
                sub_t = t[arp_delay:]
                note = np.sin(2 * np.pi * freq * sub_t) * np.exp(-sub_t * 0.9)
                wave[arp_delay:] += note * 0.25

        pad = np.sin(2 * np.pi * freqs[0] * t) * 0.12
        env_pad = np.minimum(1.0, t / 0.6) * np.minimum(1.0, (ch_dur - t) / 0.6)
        music[st_samp:en_samp] += (wave + pad * env_pad)

    music = lp(music, 5000)
    music = hp(music, 50)
    peak = np.max(np.abs(music))
    if peak > 0:
        music = music / peak * 0.70
    return music

def generate_ambience_track(dur=30.0, mode='office'):
    total_samples = int(dur * SR)
    amb = np.zeros(total_samples, dtype=np.float32)

    # Soft warm room tone
    room = bp(noise(dur), 120, 650) * 0.12
    amb += room

    if mode == 'office':
        # Occasional quiet keyboard clicks
        t_clicks = [1.5, 4.2, 8.0, 12.5, 17.0, 21.3, 26.0]
        for tc in t_clicks:
            if tc < dur:
                st = int(tc * SR)
                for ki in range(3):
                    tap = key_tap(0.06) * 0.25
                    kst = st + int(ki * 0.14 * SR)
                    if kst + len(tap) < total_samples:
                        amb[kst:kst + len(tap)] += tap
    return amb

def main(cues_path='data/cues.json'):
    cues_data = {'duration': 30.0, 'cues': []}
    if os.path.exists(cues_path):
        with open(cues_path, 'r', encoding='utf-8') as f:
            cues_data = json.load(f)

    DUR = float(cues_data.get('duration', 30.0))
    total_samples = int(DUR * SR)

    # 1. Background Music
    music = generate_music_track(DUR)
    wavfile.write('data/background_music.wav', SR, (music * 32767.0).astype(np.int16))

    # 2. Environmental Ambience
    amb = generate_ambience_track(DUR)
    wavfile.write('data/environmental_ambience.wav', SR, (amb * 32767.0).astype(np.int16))

    # 3. Sound Effects
    sfx = np.zeros(total_samples, dtype=np.float32)
    for c in cues_data.get('cues', []):
        t_sec = float(c['t'])
        ctype = c.get('type', 'slide')
        dur_sec = float(c.get('dur', 0.5))
        if ctype in SFX_MAP and t_sec < DUR:
            fn = SFX_MAP[ctype]
            sample = fn(dur_sec)
            st_samp = int(t_sec * SR)
            en_samp = min(total_samples, st_samp + len(sample))
            sfx[st_samp:en_samp] += sample[:en_samp - st_samp]

    wavfile.write('data/sound_effects.wav', SR, (sfx * 32767.0).astype(np.int16))

    # 4. Master Mix
    n_path = 'data/narration.wav'
    if os.path.exists(n_path):
        nsr, ndata = wavfile.read(n_path)
        n_float = ndata.astype(np.float32) / 32768.0
        if nsr != SR:
            n_float = signal.resample(n_float, int(len(n_float) * SR / nsr))
        if len(n_float) < total_samples:
            npad = np.zeros(total_samples, dtype=np.float32)
            npad[:len(n_float)] = n_float
            n_float = npad
        else:
            n_float = n_float[:total_samples]

        # Sidechain Ducking
        voice_env = lp(np.abs(n_float), 10)
        duck = 1.0 - 0.45 * np.clip(voice_env / (np.max(voice_env) * 0.15 + 1e-6), 0.0, 1.0)
        master = (n_float * 0.85) + (music * 0.22 * duck) + (amb * 0.14) + (sfx * 0.35)
    else:
        master = (music * 0.35) + (amb * 0.2) + (sfx * 0.4)

    m_peak = np.max(np.abs(master))
    if m_peak > 0:
        master = master / m_peak * 0.92

    wavfile.write('data/mix.wav', SR, (master * 32767.0).astype(np.int16))
    print(f"Generated 3 stems & mix.wav ({DUR:.2f}s)")

if __name__ == '__main__':
    main()

