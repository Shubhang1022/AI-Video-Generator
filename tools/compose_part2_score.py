"""AI.DUNIYA — PART 2 MUSIC SCORE SYNTHESIZER
"I BECAME THE MOST WANTED MAN" (98.00 seconds)

Dynamic narrative progression:
1. Opening Suspense & National Threat (0.0s - 12.8s) - C Minor / G Minor pizzicato groove
2. Billboard Reveal & $12k Fee Joke (12.8s - 31.9s) - Heroic sparkle -> Comedic freeze & quirky marimba
3. Security Drone Lockdown (31.9s - 44.6s) - High-tension woodblock tick, pizzicato cello ostinato, comedic silence on "I think I'll pass"
4. Crowded Market Chase & Box Gag (44.6s - 60.1s) - High-energy 136 BPM marimba gallop, box tiptoe, police delivery comedic sting
5. Mysterious Stranger in Alley (60.1s - 82.3s) - Noir intrigue, warm walking bass, gentle vibraphone/celesta chords
6. Subterranean ATM Descent & Cliffhanger (82.3s - 98.0s) - Deep warm sub-bass, mysterious bell chimes, cliffhanger chord

Zero noise hiss, zero radio static, zero distortion.
"""

import os
import math
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
TOTAL_DURATION = 98.00
TOTAL_SAMPLES = int(TOTAL_DURATION * SR)

def midi_to_freq(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))

# Notes
C1, D1, Eb1, E1, F1, G1, Ab1, A1, Bb1, B1 = 24, 26, 27, 28, 29, 31, 32, 33, 34, 35
C2, D2, Eb2, E2, F2, G2, Ab2, A2, Bb2, B2 = 36, 38, 39, 40, 41, 43, 44, 45, 46, 47
C3, D3, Eb3, E3, F3, G3, Ab3, A3, Bb3, B3 = 48, 50, 51, 52, 53, 55, 56, 57, 58, 59
C4, D4, Eb4, E4, F4, Fs4, G4, Ab4, A4, Bb4, B4 = 60, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71
C5, D5, Eb5, E5, F5, Fs5, G5, Ab5, A5, Bb5, B5 = 72, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83
C6, D6, Eb6, E6, F6, G6, A6 = 84, 86, 87, 88, 89, 91, 93

class Part2ScoreSynthesizer:
    def __init__(self, duration_sec=TOTAL_DURATION):
        self.duration = duration_sec
        self.n_samples = int(duration_sec * SR)
        self.output = np.zeros((self.n_samples, 2), dtype=np.float32)

    def add_note_stereo(self, mono_sig, start_time, pan=0.0):
        s_idx = int(start_time * SR)
        l = len(mono_sig)
        e_idx = min(self.n_samples, s_idx + l)
        actual_l = e_idx - s_idx
        if actual_l <= 0:
            return

        pan = np.clip(pan, -1.0, 1.0)
        pan_angle = (pan + 1.0) * (np.pi / 4.0)
        pan_l = np.cos(pan_angle)
        pan_r = np.sin(pan_angle)

        self.output[s_idx:e_idx, 0] += mono_sig[:actual_l] * pan_l
        self.output[s_idx:e_idx, 1] += mono_sig[:actual_l] * pan_r

    def synth_marimba(self, midi_pitch, dur=0.55, vel=0.75):
        freq = midi_to_freq(midi_pitch)
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        att = np.ones(n)
        att[:int(0.004 * SR)] = np.linspace(0, 1, int(0.004 * SR))

        d_fund = 4.0 + (freq * 0.003)
        fund = np.sin(2 * np.pi * freq * t) * np.exp(-t * d_fund)

        f_over = freq * 3.98
        over = 0.40 * np.sin(2 * np.pi * f_over * t) * np.exp(-t * (15.0 + freq * 0.008)) if f_over < SR/2 else 0

        f_strike = freq * 9.5
        strike = 0.15 * np.sin(2 * np.pi * f_strike * t) * np.exp(-t * 55.0) if f_strike < SR/2 else 0

        return (fund + over + strike) * att * vel

    def synth_pizz_bass(self, midi_pitch, dur=0.85, vel=0.85):
        freq = midi_to_freq(midi_pitch)
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        att = np.ones(n)
        att[:int(0.006 * SR)] = np.linspace(0, 1, int(0.006 * SR))

        f1 = np.sin(2 * np.pi * freq * t) * np.exp(-t * 2.8)
        f2 = 0.55 * np.sin(2 * np.pi * (freq * 2.0) * t) * np.exp(-t * 4.2)
        f3 = 0.25 * np.sin(2 * np.pi * (freq * 3.0) * t) * np.exp(-t * 6.5)

        sig = (f1 + f2 + f3) * att * vel
        b, a = signal.butter(2, 750.0 / (SR / 2), 'low')
        return signal.lfilter(b, a, sig)

    def synth_pizz_string(self, midi_pitch, dur=0.55, vel=0.65):
        freq = midi_to_freq(midi_pitch)
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        att = np.ones(n)
        att[:int(0.003 * SR)] = np.linspace(0, 1, int(0.003 * SR))

        harmonics = [1.0, 0.55, 0.35, 0.20, 0.10, 0.04]
        sig = np.zeros(n)
        for h_idx, h_amp in enumerate(harmonics, start=1):
            hf = freq * h_idx
            if hf < SR / 2:
                decay = 3.5 * h_idx + (freq * 0.004)
                sig += h_amp * np.sin(2 * np.pi * hf * t) * np.exp(-t * decay)

        b, a = signal.butter(2, [180.0 / (SR / 2), 3200.0 / (SR / 2)], 'band')
        return signal.lfilter(b, a, sig * att * vel)

    def synth_bell(self, midi_pitch, dur=1.4, vel=0.5):
        freq = midi_to_freq(midi_pitch)
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        att = np.ones(n)
        att[:int(0.002 * SR)] = np.linspace(0, 1, int(0.002 * SR))

        b1 = np.sin(2 * np.pi * freq * t) * np.exp(-t * 2.5)
        b2 = 0.35 * np.sin(2 * np.pi * (freq * 2.76) * t) * np.exp(-t * 5.0)
        b3 = 0.15 * np.sin(2 * np.pi * (freq * 5.40) * t) * np.exp(-t * 9.0)
        return (b1 + b2 + b3) * att * vel

    def synth_woodblock(self, pitch_high=False, vel=0.6):
        dur = 0.07
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        freq = 1180.0 if pitch_high else 820.0
        w1 = np.sin(2 * np.pi * freq * t) * np.exp(-t * 55.0)
        w2 = 0.4 * np.sin(2 * np.pi * (freq * 1.62) * t) * np.exp(-t * 80.0)
        return (w1 + w2) * vel

    def synth_cajon_tap(self, vel=0.55):
        dur = 0.12
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        f_inst = 52.0 + 44.0 * np.exp(-t * 35.0)
        phase = 2 * np.pi * np.cumsum(f_inst) / SR
        return np.sin(phase) * np.exp(-t * 22.0) * vel

    def synth_sub_warm(self, midi_pitch, dur=3.5, vel=0.7):
        freq = midi_to_freq(midi_pitch)
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        env = np.sin(np.pi * t / dur) ** 0.5
        sig = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2.0 * t)
        return sig * env * vel

def compose_part2_score():
    print(f"[ScoreComposer] Composing {TOTAL_DURATION}s multi-act score for Part 2...")
    syn = Part2ScoreSynthesizer(TOTAL_DURATION)

    # ==============================================================
    # 1. ACT 1: MOST WANTED MAN & NATIONAL THREAT (0.0s - 12.8s)
    # 116 BPM (beat = 0.517s, bar = 2.069s). C Minor stealth groove
    # ==============================================================
    b1 = 60.0 / 116.0
    for bar in range(6):
        t_bar = bar * (4.0 * b1)
        root = C2 if bar % 2 == 0 else G2
        syn.add_note_stereo(syn.synth_pizz_bass(root, dur=0.8), t_bar + 0.0 * b1, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_bass(Eb2 if bar % 2 == 0 else D2, dur=0.7), t_bar + 2.0 * b1, pan=-0.2)

        # Soft pulse & clockwork woodblocks
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.42), t_bar + 0.0 * b1, pan=0.0)
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.38), t_bar + 2.0 * b1, pan=0.0)
        syn.add_note_stereo(syn.synth_woodblock(False, vel=0.45), t_bar + 1.0 * b1, pan=0.3)
        syn.add_note_stereo(syn.synth_woodblock(True, vel=0.50), t_bar + 3.0 * b1, pan=0.3)

        # Quirky marimba stealth melody
        m_notes = [C4, Eb4, G4, C5] if bar % 2 == 0 else [G4, Bb4, D5, G5]
        for idx, p in enumerate(m_notes):
            syn.add_note_stereo(syn.synth_marimba(p, dur=0.45, vel=0.55), t_bar + (idx * 0.75) * b1, pan=0.1)

    # ==============================================================
    # 2. ACT 2: BILLBOARD $10,000 & $12,000 FEE JOKE (12.8s - 31.9s)
    # Grand fanfare into sudden deadpan silence & quirky bounce
    # ==============================================================
    # 12.8s - 17.5s: Billboard announcement build
    syn.add_note_stereo(syn.synth_bell(C5, dur=2.0, vel=0.7), 12.8, pan=0.2)
    syn.add_note_stereo(syn.synth_bell(G5, dur=2.0, vel=0.75), 13.2, pan=-0.2)
    syn.add_note_stereo(syn.synth_bell(C6, dur=2.5, vel=0.8), 13.6, pan=0.0)

    # 17.5s - 22.3s: "Ten thousand?! He felt valuable!" - Playful proud swagger
    b2 = 0.50
    t_val = 17.5
    for i in range(8):
        t_n = t_val + i * b2
        syn.add_note_stereo(syn.synth_pizz_bass(C3 if i % 2 == 0 else G3, dur=0.6), t_n, pan=-0.2)
        syn.add_note_stereo(syn.synth_marimba(E4 if i % 2 == 0 else G4, dur=0.4, vel=0.65), t_n + 0.25, pan=0.2)
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.45), t_n, pan=0.0)

    # 22.3s - 24.4s: "Small text underneath..." -> Music slows down
    syn.add_note_stereo(syn.synth_marimba(D4, dur=0.8, vel=0.5), 22.4, pan=0.1)
    syn.add_note_stereo(syn.synth_marimba(C4, dur=0.8, vel=0.45), 23.4, pan=-0.1)

    # 24.4s: "$12,000 fee" -> DEADPAN COMEDIC FREEZE (Complete silence under punchline)
    # Solitary ironic squeak/tap at 27.2s ("He just stood there")
    syn.add_note_stereo(syn.synth_woodblock(True, vel=0.75), 27.3, pan=0.2)
    syn.add_note_stereo(syn.synth_marimba(C3, dur=0.9, vel=0.6), 28.5, pan=0.0)

    # ==============================================================
    # 3. ACT 3: SECURITY DRONE LOCKDOWN (31.9s - 44.6s)
    # High-tension rhythmic ticking ostinato
    # ==============================================================
    b3 = 0.42
    t_drone = 31.9
    for i in range(24):
        t_step = t_drone + i * b3
        if t_step > 42.0:
            break
        # Fast ticking clockwork
        syn.add_note_stereo(syn.synth_woodblock(i % 2 == 1, vel=0.50), t_step, pan=-0.3 if i % 2 == 0 else 0.3)
        # Pulsing D minor cello pizzicato
        if i % 2 == 0:
            syn.add_note_stereo(syn.synth_pizz_string(D3, dur=0.4, vel=0.6), t_step, pan=0.2)
            syn.add_note_stereo(syn.synth_pizz_string(A3, dur=0.4, vel=0.55), t_step, pan=-0.2)
        if i % 4 == 0:
            syn.add_note_stereo(syn.synth_cajon_tap(vel=0.55), t_step, pan=0.0)

    # Comedic silence gap at 42.14s: "You know what? I think I'll pass."

    # ==============================================================
    # 4. ACT 4: MARKETPLACE CHASE & CARDBOARD BOX GAG (44.6s - 60.1s)
    # 136 BPM energetic sprint, box stealth, and police delivery sting
    # ==============================================================
    b4 = 60.0 / 136.0  # 0.441s
    t_chase = 44.6
    # 44.6s - 49.7s: Rapid chase into market
    for i in range(11):
        t_step = t_chase + i * b4
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.65), t_step, pan=0.0)
        syn.add_note_stereo(syn.synth_woodblock(i % 2 == 0, vel=0.6), t_step + b4 * 0.5, pan=0.25)
        syn.add_note_stereo(syn.synth_marimba([C5, D5, Eb5, G5][i % 4], dur=0.35, vel=0.7), t_step, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_bass(C2 if i % 4 < 2 else G2, dur=0.5, vel=0.8), t_step, pan=0.0)

    # 49.7s - 54.5s: "Three glorious seconds in the box" -> Whimsical tiptoe marimba
    t_box = 49.7
    for j in range(8):
        t_step = t_box + j * 0.58
        syn.add_note_stereo(syn.synth_marimba([G4, B4, D5, G5][j % 4], dur=0.35, vel=0.5), t_step, pan=0.1)

    # 54.5s: "Delivery for the police station!" -> Comedic ascending glissando
    for k, p in enumerate([C4, Eb4, F4, G4, Bb4, C5, Eb5, G5]):
        syn.add_note_stereo(syn.synth_marimba(p, dur=0.25, vel=0.75), 54.6 + k * 0.12, pan=0.0)

    # 57.7s: "Jumped out and ran into narrow alley"
    for m in range(5):
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.6), 57.7 + m * 0.45, pan=0.0)
        syn.add_note_stereo(syn.synth_woodblock(True, vel=0.55), 57.7 + m * 0.45 + 0.22, pan=0.2)

    # ==============================================================
    # 5. ACT 5: ALLEY AMBUSH & MYSTERIOUS STRANGER (60.1s - 82.3s)
    # Noir jazz intrigue, walking bass, warm vibraphone chords
    # ==============================================================
    b5 = 0.62  # 97 BPM relaxed noir pulse
    t_alley = 60.1
    # 60.1s: Grab accent
    syn.add_note_stereo(syn.synth_bell(F4, dur=1.5, vel=0.7), 60.1, pan=0.0)
    syn.add_note_stereo(syn.synth_pizz_bass(D2, dur=1.2, vel=0.85), 60.2, pan=-0.2)

    # Cool, mysterious walking groove
    for bar in range(16):
        t_bar = t_alley + 2.5 + bar * (2.0 * b5)
        if t_bar > 82.0:
            break
        # Walking acoustic bass: D -> F -> G -> Ab -> A
        bass_notes = [D2, F2, G2, Ab2, A2, G2, F2, D2]
        syn.add_note_stereo(syn.synth_pizz_bass(bass_notes[bar % len(bass_notes)], dur=0.9), t_bar, pan=-0.25)
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.35), t_bar, pan=0.0)
        syn.add_note_stereo(syn.synth_woodblock(False, vel=0.4), t_bar + b5, pan=0.3)

        # Celesta / Vibraphone mystery chimes
        chime_notes = [A4, C5, E5, G5] if bar % 2 == 0 else [F4, A4, C5, Eb5]
        for ci, cp in enumerate(chime_notes):
            syn.add_note_stereo(syn.synth_bell(cp, dur=1.2, vel=0.45), t_bar + ci * (b5 * 0.5), pan=0.2)

    # ==============================================================
    # 6. ACT 6: HIDDEN ATM DESCENT & CLIFFHANGER (82.3s - 98.0s)
    # Deep warm sub-harmonic drone, ethereal chimes, unresolved minor 9th
    # ==============================================================
    # 82.3s: ATM mechanism unlocks -> Low warm sub sweep
    syn.add_note_stereo(syn.synth_sub_warm(C2, dur=6.0, vel=0.75), 82.4, pan=0.0)
    syn.add_note_stereo(syn.synth_bell(G4, dur=2.5, vel=0.6), 82.8, pan=-0.2)
    syn.add_note_stereo(syn.synth_bell(D5, dur=2.5, vel=0.65), 84.0, pan=0.2)

    # 86.8s: "Alex looked down... Is it free?"
    syn.add_note_stereo(syn.synth_sub_warm(Ab1, dur=6.0, vel=0.70), 86.8, pan=0.0)
    syn.add_note_stereo(syn.synth_bell(C5, dur=3.0, vel=0.6), 87.5, pan=0.0)
    syn.add_note_stereo(syn.synth_bell(Eb5, dur=3.0, vel=0.6), 89.0, pan=0.2)

    # 90.29s: Stranger: "For now." -> Dramatic deep low C sub strike
    syn.add_note_stereo(syn.synth_sub_warm(C1, dur=7.5, vel=0.85), 90.3, pan=0.0)
    syn.add_note_stereo(syn.synth_bell(G4, dur=4.0, vel=0.7), 90.5, pan=-0.2)
    syn.add_note_stereo(syn.synth_bell(D5, dur=4.0, vel=0.75), 90.7, pan=0.2)

    # 95.8s: Cliffhanger chord (C minor 9th sustained into silence)
    syn.add_note_stereo(syn.synth_sub_warm(C2, dur=3.5, vel=0.75), 95.8, pan=0.0)
    syn.add_note_stereo(syn.synth_bell(Eb4, dur=3.5, vel=0.7), 95.9, pan=-0.2)
    syn.add_note_stereo(syn.synth_bell(G4, dur=3.5, vel=0.7), 96.0, pan=0.0)
    syn.add_note_stereo(syn.synth_bell(Bb4, dur=3.5, vel=0.7), 96.1, pan=0.2)
    syn.add_note_stereo(syn.synth_bell(D5, dur=3.5, vel=0.75), 96.2, pan=0.3)

    # Normalize to -1.5 dBFS True Peak with soft limiter
    max_val = np.max(np.abs(syn.output))
    if max_val > 0.001:
        target_peak = 0.85
        syn.output = (syn.output / max_val) * target_peak

    out_path = "assets/audio/music/comedy/zero_dollar_city_part2_score.wav"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    wavfile.write(out_path, SR, (syn.output * 32767.0).astype(np.int16))
    print(f"[✓] Saved pristine noise-free Part 2 score to {out_path}")
    return out_path

if __name__ == "__main__":
    compose_part2_score()
