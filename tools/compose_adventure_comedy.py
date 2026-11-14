"""AI.DUNIYA — ADVENTURE COMEDY PROCEDURAL SCORE GENERATOR
Composes a high-fidelity, clean, organic, light adventure-comedy musical score
for "Welcome to Zero Dollar City - Part 1" (88.10 seconds).

Instrumentation:
- Acoustic Upright Bass (Pizzicato / Warm Woody Thud)
- Rosewood Marimba (Tuned Fundamental + 4x Overtone + Wooden Strike)
- Pizzicato Strings (Violin & Cello Section Plucks)
- Celesta & Glockenspiel (Pure Crystalline High Chimes)
- Acoustic Woodblocks & Soft Cajon Tap (Zero Noise / Zero Hiss)

NO broadband white noise, NO radio static, NO harsh distorted risers.
"""

import os
import math
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
TOTAL_DURATION = 88.10
TOTAL_SAMPLES = int(TOTAL_DURATION * SR)

def midi_to_freq(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))

# Pre-defined notes
C2, D2, E2, F2, G2, A2, B2 = 36, 38, 40, 41, 43, 45, 47
C3, D3, E3, F3, G3, A3, B3 = 48, 50, 52, 53, 55, 57, 59
C4, D4, E4, F4, G4, A4, B4 = 60, 62, 64, 65, 67, 69, 71
C5, D5, E5, F5, G5, A5, B5 = 72, 74, 76, 77, 79, 81, 83
C6, D6, E6, F6, Fs6, G6, A6, B6 = 84, 86, 88, 89, 90, 91, 93, 95

# Sharps/Flats
Cs2, Ds2, Fs2, Gs2, As2 = 37, 39, 42, 44, 46
Cs3, Ds3, Fs3, Gs3, As3 = 49, 51, 54, 56, 58
Cs4, Ds4, Fs4, Gs4, As4 = 61, 63, 66, 68, 70
Cs5, Ds5, Fs5, Gs5, As5 = 73, 75, 78, 80, 82

# Common flat aliases
Bb2, Eb2, Ab2 = As2, Ds2, Gs2
Bb3, Eb3, Ab3 = As3, Ds3, Gs3
Bb4, Eb4, Ab4 = As4, Ds4, Gs4

class ScoreSynthesizer:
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
            
        # Constant power pan: pan in [-1.0, 1.0]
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
        
        # Attack envelope (4ms soft rise to avoid clicking)
        n_att = int(0.004 * SR)
        att = np.ones(n)
        att[:n_att] = np.linspace(0, 1, n_att)
        
        # Rosewood bar physics:
        # 1. Fundamental mode
        d_fund = 4.0 + (freq * 0.003)
        fund = np.sin(2 * np.pi * freq * t) * np.exp(-t * d_fund)
        
        # 2. First overtone tuned to almost exactly 4x (3.98x) fundamental
        f_over = freq * 3.98
        if f_over < SR / 2:
            d_over = 15.0 + (freq * 0.008)
            over = 0.40 * np.sin(2 * np.pi * f_over * t) * np.exp(-t * d_over)
        else:
            over = 0.0
            
        # 3. Wooden mallet contact transient (9.5x fundamental, fast 40ms decay)
        f_strike = freq * 9.5
        if f_strike < SR / 2:
            strike = 0.15 * np.sin(2 * np.pi * f_strike * t) * np.exp(-t * 55.0)
        else:
            strike = 0.0
            
        sig = (fund + over + strike) * att * vel
        return sig

    def synth_pizz_bass(self, midi_pitch, dur=0.85, vel=0.85):
        freq = midi_to_freq(midi_pitch)
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        
        n_att = int(0.006 * SR)
        att = np.ones(n)
        att[:n_att] = np.linspace(0, 1, n_att)
        
        # Acoustic upright bass:
        # Fundamental + strong 2nd harmonic (octave warmth) + 3rd harmonic (string edge)
        f1 = np.sin(2 * np.pi * freq * t) * np.exp(-t * 2.8)
        f2 = 0.55 * np.sin(2 * np.pi * (freq * 2.0) * t) * np.exp(-t * 4.2)
        f3 = 0.25 * np.sin(2 * np.pi * (freq * 3.0) * t) * np.exp(-t * 6.5)
        
        sig = (f1 + f2 + f3) * att * vel
        # Gentle low-pass at 750Hz to ensure smooth woody roundness
        b, a = signal.butter(2, 750.0 / (SR / 2), 'low')
        sig = signal.lfilter(b, a, sig)
        return sig

    def synth_pizz_string(self, midi_pitch, dur=0.6, vel=0.65):
        freq = midi_to_freq(midi_pitch)
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        
        n_att = int(0.003 * SR)
        att = np.ones(n)
        att[:n_att] = np.linspace(0, 1, n_att)
        
        harmonics = [1.0, 0.55, 0.35, 0.20, 0.10, 0.04]
        sig = np.zeros(n)
        for h_idx, h_amp in enumerate(harmonics, start=1):
            hf = freq * h_idx
            if hf < SR / 2:
                decay = 3.5 * h_idx + (freq * 0.004)
                sig += h_amp * np.sin(2 * np.pi * hf * t) * np.exp(-t * decay)
                
        sig = sig * att * vel
        # Body resonance filter (warm violin/cello air cavity)
        b, a = signal.butter(2, [180.0 / (SR / 2), 3200.0 / (SR / 2)], 'band')
        sig = signal.lfilter(b, a, sig)
        return sig

    def synth_bell(self, midi_pitch, dur=1.2, vel=0.5):
        freq = midi_to_freq(midi_pitch)
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        
        n_att = int(0.002 * SR)
        att = np.ones(n)
        att[:n_att] = np.linspace(0, 1, n_att)
        
        # Celesta / glockenspiel bell modes
        b1 = np.sin(2 * np.pi * freq * t) * np.exp(-t * 3.2)
        b2 = 0.35 * np.sin(2 * np.pi * (freq * 2.76) * t) * np.exp(-t * 6.0)
        b3 = 0.15 * np.sin(2 * np.pi * (freq * 5.40) * t) * np.exp(-t * 11.0)
        
        sig = (b1 + b2 + b3) * att * vel
        return sig

    def synth_woodblock(self, pitch_high=False, vel=0.6):
        dur = 0.08
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        freq = 1150.0 if pitch_high else 780.0
        
        n_att = int(0.001 * SR)
        att = np.ones(n)
        att[:n_att] = np.linspace(0, 1, n_att)
        
        w1 = np.sin(2 * np.pi * freq * t) * np.exp(-t * 55.0)
        w2 = 0.4 * np.sin(2 * np.pi * (freq * 1.62) * t) * np.exp(-t * 80.0)
        return (w1 + w2) * att * vel

    def synth_cajon_tap(self, vel=0.55):
        dur = 0.14
        n = int(dur * SR)
        t = np.linspace(0, dur, n, endpoint=False)
        
        # Pitch glide 90Hz -> 48Hz
        f_inst = 48.0 + 42.0 * np.exp(-t * 35.0)
        phase = 2 * np.pi * np.cumsum(f_inst) / SR
        kick = np.sin(phase) * np.exp(-t * 22.0)
        return kick * vel

def compose_full_score():
    print("[ScoreComposer] Generating 88.10s clean adventure-comedy orchestral score...")
    syn = ScoreSynthesizer(TOTAL_DURATION)
    
    # -------------------------------------------------------------
    # ACT 1: SUNNY MORNING WALK (0.00s - 11.53s)
    # Key: C Major, 118 BPM (beat = 0.5085s, bar = 2.034s)
    # Playful, quirky, bright, acoustic bounce
    # -------------------------------------------------------------
    bpm_1 = 118.0
    beat_1 = 60.0 / bpm_1
    act1_end = 11.53
    
    # Bass progression: C -> Am -> F -> G7 -> C -> G
    bass_prog_1 = [
        [C2, G2],   # Bar 0 (0.0s): C
        [A2, E2],   # Bar 1 (2.03s): Am
        [F2, C2],   # Bar 2 (4.07s): F
        [G2, D2],   # Bar 3 (6.10s): G
        [C2, G2],   # Bar 4 (8.14s): C
        [B2, G2],   # Bar 5 (10.17s): G/B
    ]
    
    # Marimba motifs for Act 1
    marimba_motifs_1 = [
        # Bar 0: C - E - G - C5 bouncing
        [(0.0, E4), (0.5, G4), (1.0, C5), (1.5, G4), (2.0, E4), (2.5, G4), (3.0, C4)],
        # Bar 1: A - C - E - A4
        [(0.0, C4), (0.5, E4), (1.0, A4), (1.5, E4), (2.0, C4), (2.5, E4), (3.0, A3)],
        # Bar 2: F - A - C - F5
        [(0.0, F4), (0.5, A4), (1.0, C5), (1.5, A4), (2.0, F4), (2.5, A4), (3.0, C5)],
        # Bar 3: G - B - D - G5 (Toast drops around 6.6s)
        [(0.0, G4), (0.5, B4), (1.0, D5), (1.5, B4), (2.0, G4), (2.5, D5), (3.0, G5)],
        # Bar 4: C - E - G
        [(0.0, E4), (0.5, G4), (1.0, C5), (1.5, E5), (2.0, D5), (2.5, C5), (3.0, G4)],
        # Bar 5: G - B - D
        [(0.0, D4), (0.5, G4), (1.0, B4), (1.5, D5), (2.0, B4), (2.5, G4), (3.0, D4)],
    ]
    
    for bar_idx in range(6):
        t_bar = bar_idx * (4.0 * beat_1)
        if t_bar >= act1_end:
            break
            
        b_pair = bass_prog_1[bar_idx]
        # Bass on beat 0 and beat 2
        syn.add_note_stereo(syn.synth_pizz_bass(b_pair[0], dur=0.9), t_bar + 0.0 * beat_1, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_bass(b_pair[1], dur=0.9), t_bar + 2.0 * beat_1, pan=-0.2)
        
        # Soft cajon pulse on beat 0 & 2
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.45), t_bar + 0.0 * beat_1, pan=0.0)
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.40), t_bar + 2.0 * beat_1, pan=0.0)
        
        # Woodblock on beat 1 & 3 (backbeat tick)
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=False, vel=0.5), t_bar + 1.0 * beat_1, pan=0.3)
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=True, vel=0.55), t_bar + 3.0 * beat_1, pan=0.3)
        
        # Pizzicato string chording on beats 1 and 3
        syn.add_note_stereo(syn.synth_pizz_string(E4, dur=0.4, vel=0.45), t_bar + 1.0 * beat_1, pan=0.35)
        syn.add_note_stereo(syn.synth_pizz_string(G4, dur=0.4, vel=0.45), t_bar + 1.0 * beat_1, pan=0.45)
        syn.add_note_stereo(syn.synth_pizz_string(E4, dur=0.4, vel=0.45), t_bar + 3.0 * beat_1, pan=0.35)
        syn.add_note_stereo(syn.synth_pizz_string(G4, dur=0.4, vel=0.45), t_bar + 3.0 * beat_1, pan=0.45)
        
        # Marimba melodic notes
        for b_offset, p in marimba_motifs_1[bar_idx]:
            t_note = t_bar + b_offset * beat_1
            if t_note < act1_end:
                pan_m = -0.3 + (p - 60) * 0.03
                syn.add_note_stereo(syn.synth_marimba(p, dur=0.48, vel=0.68), t_note, pan=pan_m)
                
    # High bell sparkle on toast appearance (6.6s)
    syn.add_note_stereo(syn.synth_bell(E6, dur=1.2, vel=0.5), 6.60, pan=0.2)
    syn.add_note_stereo(syn.synth_bell(G6, dur=1.2, vel=0.45), 6.85, pan=0.4)

    # -------------------------------------------------------------
    # ACT 2: INCREDULITY & SMARTWATCH COUNTDOWN (11.53s - 26.71s)
    # Key: D minor / A minor, 112 BPM (beat = 0.5357s)
    # Quizzical tiptoe comedy, humorous chromatic descent on breaths
    # -------------------------------------------------------------
    bpm_2 = 112.0
    beat_2 = 60.0 / bpm_2
    t_start_2 = 11.53
    act2_end = 26.71
    
    # 11.53s - 20.3s: Alex laughs, checks watch: $100
    tiptoe_notes_2 = [
        # (bar, beat, pitch, vel)
        (0, 0.0, D3, 0.65), (0, 1.0, F3, 0.55), (0, 2.0, A3, 0.60), (0, 3.0, D4, 0.55),
        (1, 0.0, G3, 0.65), (1, 1.5, Bb3, 0.55), (1, 2.0, D4, 0.60), (1, 3.0, G4, 0.55),
        (2, 0.0, A2, 0.65), (2, 1.0, Cs3, 0.55), (2, 2.0, E3, 0.60), (2, 3.0, A3, 0.55),
        (3, 0.0, D3, 0.70), (3, 1.5, A3, 0.55), (3, 2.0, F3, 0.60), (3, 3.0, D3, 0.50),
    ]
    for bar_i, b_i, p, v in tiptoe_notes_2:
        t_n = t_start_2 + (bar_i * 4.0 + b_i) * beat_2
        if t_n < 20.0:
            syn.add_note_stereo(syn.synth_pizz_string(p, dur=0.5, vel=v), t_n, pan=-0.25)
            # Marimba echo
            syn.add_note_stereo(syn.synth_marimba(p + 12, dur=0.4, vel=v * 0.75), t_n + 0.12, pan=0.25)
            # Soft tiptoe woodblock
            syn.add_note_stereo(syn.synth_woodblock(pitch_high=True, vel=0.35), t_n, pan=0.1)

    # $100 Watch Chime at 19.1s
    syn.add_note_stereo(syn.synth_bell(C6, dur=1.5, vel=0.65), 19.10, pan=0.1)
    syn.add_note_stereo(syn.synth_bell(E6, dur=1.5, vel=0.60), 19.25, pan=0.3)
    
    # 20.31s - 24.0s: The Deductions ($99 at 21.2s, $98 at 22.9s)
    # Comical chromatic descent: D -> C# -> C -> B
    countdown_steps = [
        (20.35, D3, "D: start breath"),
        (21.20, Cs3, "Cs: Breath 1 ($99 deducted)"),
        (22.05, C3, "C: anticipation"),
        (22.90, B2, "B: Breath 2 ($98 deducted)"),
    ]
    for t_c, p, desc in countdown_steps:
        # Pizzicato cello descent
        syn.add_note_stereo(syn.synth_pizz_bass(p, dur=0.85, vel=0.85), t_c, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_string(p + 12, dur=0.6, vel=0.75), t_c, pan=0.25)
        # Comical wooden clock tick
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=False, vel=0.6), t_c, pan=0.0)
        
    # 24.0s - 26.71s: Realisation & jaw drop
    # Sustained comical low Bb pizzicato with comedic slide
    syn.add_note_stereo(syn.synth_pizz_bass(As2, dur=1.8, vel=0.9), 24.20, pan=0.0)
    syn.add_note_stereo(syn.synth_pizz_string(F3, dur=1.2, vel=0.6), 24.20, pan=-0.3)
    syn.add_note_stereo(syn.synth_pizz_string(D4, dur=1.2, vel=0.6), 24.20, pan=0.3)
    # Comedic hesitation tap at 26.0s
    syn.add_note_stereo(syn.synth_woodblock(pitch_high=True, vel=0.5), 26.00, pan=0.2)
    syn.add_note_stereo(syn.synth_woodblock(pitch_high=False, vel=0.6), 26.35, pan=-0.2)

    # -------------------------------------------------------------
    # ACT 3: THE COMEDIC WADDLE & SUBSCRIPTION PLAN (26.71s - 44.85s)
    # Key: F Major / Bb Major, 124 BPM (beat = 0.4839s)
    # Jaunty ragtime / cartoon bounce, syncopated comedic stride
    # -------------------------------------------------------------
    bpm_3 = 124.0
    beat_3 = 60.0 / bpm_3
    t_start_3 = 26.71
    act3_end = 44.85
    
    # 9 bars of 4 beats = ~17.42 seconds (26.71s to 44.13s)
    chords_3 = [
        (F2, C2, [A3, C4, F4]),    # Bar 0 (26.7s): F
        (Bb2, F2, [Bb3, D4, F4]),  # Bar 1 (28.6s): Bb
        (G2, D2, [B3, D4, G4]),    # Bar 2 (30.6s): G7
        (C2, G2, [G3, C4, E4]),    # Bar 3 (32.5s): C (Walking $5 sign!)
        (F2, C2, [A3, C4, F4]),    # Bar 4 (34.5s): F
        (D2, A2, [F3, A3, D4]),    # Bar 5 (36.4s): Dm (Sitting $10 at 35.5s, Wi-Fi $20 at 37.5s)
        (G2, D2, [Bb3, D4, G4]),   # Bar 6 (38.3s): Gm
        (C2, G2, [G3, C4, E4]),    # Bar 7 (40.3s): C7 (living inside a subscription plan)
        (F2, C2, [A3, C4, F4]),    # Bar 8 (42.2s): F resolution
    ]
    
    for bar_i, (b_root, b_fifth, chord_v) in enumerate(chords_3):
        t_bar = t_start_3 + bar_i * (4.0 * beat_3)
        if t_bar >= act3_end:
            break
            
        # Upright bass: root on 0, fifth on 2
        syn.add_note_stereo(syn.synth_pizz_bass(b_root, dur=0.85, vel=0.82), t_bar + 0.0 * beat_3, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_bass(b_fifth, dur=0.85, vel=0.78), t_bar + 2.0 * beat_3, pan=-0.2)
        
        # Soft cajon groove
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.45), t_bar + 0.0 * beat_3, pan=0.0)
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.40), t_bar + 2.0 * beat_3, pan=0.0)
        
        # Woodblocks on beats 1 & 3
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=False, vel=0.45), t_bar + 1.0 * beat_3, pan=0.25)
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=True, vel=0.50), t_bar + 3.0 * beat_3, pan=0.25)
        
        # Pizzicato string chording on offbeats (0.5, 1.5, 2.5, 3.5)
        for offbeat in [1.0, 3.0]:
            t_off = t_bar + offbeat * beat_3
            for cp in chord_v:
                syn.add_note_stereo(syn.synth_pizz_string(cp, dur=0.35, vel=0.40), t_off, pan=0.3)
                
        # Marimba ragtime / cartoon melody
        # Playful syncopated pattern
        m_offsets = [(0.0, chord_v[0]), (0.5, chord_v[1]), (1.5, chord_v[2]), (2.5, chord_v[1]), (3.0, chord_v[2])]
        for bo, mp in m_offsets:
            t_m = t_bar + bo * beat_3
            if t_m < act3_end:
                syn.add_note_stereo(syn.synth_marimba(mp + 12, dur=0.42, vel=0.62), t_m, pan=0.15)
                
    # Sign Accent Highlights
    # 32.5s: Walking $5/block
    syn.add_note_stereo(syn.synth_marimba(C6, dur=0.4, vel=0.7), 32.50, pan=0.4)
    # 35.5s: Sitting $10
    syn.add_note_stereo(syn.synth_marimba(D6, dur=0.4, vel=0.7), 35.50, pan=0.4)
    # 37.5s: Wi-Fi $20
    syn.add_note_stereo(syn.synth_marimba(E6, dur=0.4, vel=0.7), 37.50, pan=0.4)
    syn.add_note_stereo(syn.synth_bell(G6, dur=1.2, vel=0.5), 37.80, pan=0.3)

    # -------------------------------------------------------------
    # ACT 4: THE BEACON OF HOPE — FREE MONEY! (44.85s - 52.49s)
    # Key: D Major, 130 BPM (beat = 0.4615s)
    # Uplifting, mock-heroic adventure stride, celebratory momentum
    # -------------------------------------------------------------
    bpm_4 = 130.0
    beat_4 = 60.0 / bpm_4
    t_start_4 = 44.85
    act4_end = 52.49
    
    # 4 bars: D -> G -> A -> D
    chords_4 = [
        (D2, A2, [Fs4, A4, D5]),   # Bar 0 (44.85s): D
        (G2, D2, [G4, B4, D5]),    # Bar 1 (46.70s): G
        (A2, E2, [G4, A4, Cs5]),   # Bar 2 (48.54s): A7
        (D2, A2, [Fs4, A4, D5]),   # Bar 3 (50.39s): D (Alex sprints towards building!)
    ]
    
    for bar_i, (b_root, b_fifth, chord_v) in enumerate(chords_4):
        t_bar = t_start_4 + bar_i * (4.0 * beat_4)
        if t_bar >= act4_end:
            break
            
        # Galloping bass line
        syn.add_note_stereo(syn.synth_pizz_bass(b_root, dur=0.75, vel=0.88), t_bar + 0.0 * beat_4, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_bass(b_fifth, dur=0.75, vel=0.82), t_bar + 2.0 * beat_4, pan=-0.2)
        
        # Soft cajon pulse
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.55), t_bar + 0.0 * beat_4, pan=0.0)
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.50), t_bar + 2.0 * beat_4, pan=0.0)
        
        # Woodblock gallop
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=False, vel=0.5), t_bar + 1.0 * beat_4, pan=0.2)
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=True, vel=0.55), t_bar + 3.0 * beat_4, pan=0.2)
        
        # Ascending pizzicato violin runs
        for sub_i, note_p in enumerate([chord_v[0], chord_v[1], chord_v[2], chord_v[2] + 2]):
            t_run = t_bar + sub_i * beat_4
            if t_run < act4_end:
                syn.add_note_stereo(syn.synth_pizz_string(note_p, dur=0.45, vel=0.60), t_run, pan=0.35)
                syn.add_note_stereo(syn.synth_marimba(note_p, dur=0.42, vel=0.65), t_run, pan=-0.15)
                
    # Celesta shimmer at "FREE MONEY" building reveal (45.2s)
    syn.add_note_stereo(syn.synth_bell(D6, dur=1.5, vel=0.65), 45.20, pan=-0.2)
    syn.add_note_stereo(syn.synth_bell(Fs6, dur=1.5, vel=0.65), 45.45, pan=0.2)
    syn.add_note_stereo(syn.synth_bell(A6, dur=1.5, vel=0.60), 45.70, pan=0.0)

    # -------------------------------------------------------------
    # ACT 5: GUARD STAND-OFF & BUREAUCRATIC SUSPENSE (52.49s - 70.25s)
    # Key: G minor, 112 BPM (beat = 0.5357s)
    # Stealthy, humorous pizzicato suspense, NO harsh noise, NO static
    # -------------------------------------------------------------
    bpm_5 = 112.0
    beat_5 = 60.0 / bpm_5
    t_start_5 = 52.49
    act5_end = 70.25
    
    # 8 bars: G minor stealth groove
    # G1 -> D2 -> G1 -> Eb2 -> G1 -> D2 -> G1 -> F#2
    chords_5 = [
        (G2, D2, [Bb3, D4, G4]),   # Bar 0 (52.5s): Guard blocks entrance!
        (G2, Ds2, [Bb3, Ds4, G4]), # Bar 1 (54.6s): Entry tax $100
        (G2, D2, [Bb3, D4, G4]),   # Bar 2 (56.8s): Guard announcement
        (G2, C2, [A3, C4, Fs4]),   # Bar 3 (58.9s): Alex checks watch: $20
        (G2, D2, [Bb3, D4, G4]),   # Bar 4 (61.1s): Alex pleads broke
        (G2, Ds2, [Bb3, Ds4, G4]), # Bar 5 (63.2s): Struggling to breathe
        (G2, D2, [Bb3, D4, G4]),   # Bar 6 (65.3s): Guard scans account
        (G2, Fs2, [A3, D4, Fs4]),  # Bar 7 (67.5s): "Unpaid breathing taxes"
    ]
    
    for bar_i, (b_root, b_step, chord_v) in enumerate(chords_5):
        t_bar = t_start_5 + bar_i * (4.0 * beat_5)
        if t_bar >= act5_end:
            break
            
        # Stealthy pizzicato bass line (quizzical, stealthy)
        syn.add_note_stereo(syn.synth_pizz_bass(b_root, dur=0.9, vel=0.82), t_bar + 0.0 * beat_5, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_bass(b_step, dur=0.9, vel=0.76), t_bar + 2.0 * beat_5, pan=-0.2)
        
        # Soft stealth woodblock on beat 1 and 3
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=False, vel=0.40), t_bar + 1.0 * beat_5, pan=0.2)
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=True, vel=0.42), t_bar + 3.0 * beat_5, pan=0.2)
        
        # Mysterious, inquisitive marimba staccato plucks
        for m_sub, mp in enumerate([chord_v[0], chord_v[1], chord_v[2]]):
            t_m = t_bar + (m_sub * 1.0 + 0.5) * beat_5
            if t_m < act5_end:
                syn.add_note_stereo(syn.synth_marimba(mp + 12, dur=0.45, vel=0.55), t_m, pan=0.25)
                syn.add_note_stereo(syn.synth_pizz_string(mp, dur=0.5, vel=0.45), t_m, pan=-0.3)
                
    # Specific Dialogue Accents:
    # 58.0s: Guard "Entry tax: One hundred dollars" -> low cello accent
    syn.add_note_stereo(syn.synth_pizz_bass(D2, dur=1.2, vel=0.9), 58.00, pan=-0.1)
    # 60.1s: Alex "$20" -> high quizzical marimba ping
    syn.add_note_stereo(syn.synth_marimba(G5, dur=0.5, vel=0.7), 60.10, pan=0.3)
    syn.add_note_stereo(syn.synth_bell(D6, dur=1.0, vel=0.5), 60.30, pan=0.3)
    # 67.7s: Guard "unpaid breathing taxes" -> tense quiet ticking
    for tick_t in [68.0, 68.5, 69.0, 69.5, 70.0]:
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=True, vel=0.45), tick_t, pan=0.0)

    # -------------------------------------------------------------
    # ACT 6: THE PURSUIT CHASE & COMEDIC CLIFFHANGER (70.25s - 88.10s)
    # 70.25s - 75.56s: Alex freezes, guard raises whistle, blows at 71.8s!
    # 75.56s - 88.10s: HE RUNS! High-octane comedic pursuit (144 BPM, A minor)
    # -------------------------------------------------------------
    # 70.25s - 75.5s: Tension hold & acceleration
    syn.add_note_stereo(syn.synth_pizz_bass(A2, dur=2.5, vel=0.9), 70.30, pan=0.0)
    syn.add_note_stereo(syn.synth_pizz_string(E4, dur=1.5, vel=0.6), 70.30, pan=0.2)
    syn.add_note_stereo(syn.synth_pizz_string(A4, dur=1.5, vel=0.6), 70.30, pan=-0.2)
    
    # 72.8s: "fastest financial decision of his life" -> drum acceleration roll
    t_roll = np.linspace(73.0, 75.4, 12)
    for i, tr in enumerate(t_roll):
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.35 + i * 0.04), tr, pan=0.0)
        syn.add_note_stereo(syn.synth_woodblock(pitch_high=(i % 2 == 0), vel=0.35 + i * 0.04), tr, pan=0.2 * ((-1)**i))
        
    # 75.56s - 88.10s: FULL-THROTTLE PURSUIT! (144 BPM, beat = 0.4167s)
    bpm_6 = 144.0
    beat_6 = 60.0 / bpm_6
    t_chase = 75.56
    
    chords_6 = [
        (A2, E2, [A3, C4, E4]),    # Bar 0 (75.56s): HE RUNS!
        (F2, C2, [A3, C4, F4]),    # Bar 1 (77.22s): Sprinting
        (D2, A2, [F3, A3, D4]),    # Bar 2 (78.89s): WANTED: ONE VERY BROKE MAN
        (E2, B2, [Gs3, B3, E4]),   # Bar 3 (80.56s): Bounty $0.00!
        (A2, E2, [A3, C4, E4]),    # Bar 4 (82.22s): First criminal in history
        (F2, C2, [A3, C4, F4]),    # Bar 5 (83.89s): Arrested for being
        (D2, A2, [F3, A3, D4]),    # Bar 6 (85.56s): Too poor to breathe!
        (E2, E2, [Gs3, B3, E4]),   # Bar 7 (87.22s): Final punch flourish
    ]
    
    for bar_i, (b_root, b_fifth, chord_v) in enumerate(chords_6):
        t_bar = t_chase + bar_i * (4.0 * beat_6)
        if t_bar >= TOTAL_DURATION:
            break
            
        # Driving galloping bass
        syn.add_note_stereo(syn.synth_pizz_bass(b_root, dur=0.6, vel=0.95), t_bar + 0.0 * beat_6, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_bass(b_root, dur=0.5, vel=0.85), t_bar + 1.0 * beat_6, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_bass(b_fifth, dur=0.6, vel=0.90), t_bar + 2.0 * beat_6, pan=-0.2)
        syn.add_note_stereo(syn.synth_pizz_bass(b_root, dur=0.5, vel=0.85), t_bar + 3.0 * beat_6, pan=-0.2)
        
        # High-energy cajon kicks
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.65), t_bar + 0.0 * beat_6, pan=0.0)
        syn.add_note_stereo(syn.synth_cajon_tap(vel=0.60), t_bar + 2.0 * beat_6, pan=0.0)
        
        # Woodblocks rapid sixteenth accents
        for sub_w in [0.5, 1.5, 2.5, 3.5]:
            syn.add_note_stereo(syn.synth_woodblock(pitch_high=(sub_w > 2.0), vel=0.55), t_bar + sub_w * beat_6, pan=0.25)
            
        # Fast running marimba arpeggio (virtuosic comedy pursuit)
        m_pursuit = [(0.0, chord_v[0]), (0.5, chord_v[1]), (1.0, chord_v[2]), (1.5, chord_v[1] + 12),
                     (2.0, chord_v[2] + 12), (2.5, chord_v[1] + 12), (3.0, chord_v[2]), (3.5, chord_v[0])]
        for bo, mp in m_pursuit:
            t_m = t_bar + bo * beat_6
            if t_m < TOTAL_DURATION:
                syn.add_note_stereo(syn.synth_marimba(mp + 12, dur=0.35, vel=0.75), t_m, pan=0.1)
                
        # Staccato string ensemble punches
        syn.add_note_stereo(syn.synth_pizz_string(chord_v[0], dur=0.35, vel=0.65), t_bar + 1.0 * beat_6, pan=0.3)
        syn.add_note_stereo(syn.synth_pizz_string(chord_v[2], dur=0.35, vel=0.65), t_bar + 1.0 * beat_6, pan=0.4)
        syn.add_note_stereo(syn.synth_pizz_string(chord_v[0], dur=0.35, vel=0.65), t_bar + 3.0 * beat_6, pan=0.3)
        syn.add_note_stereo(syn.synth_pizz_string(chord_v[2], dur=0.35, vel=0.65), t_bar + 3.0 * beat_6, pan=0.4)
        
    # 79.4s: WANTED: ONE VERY BROKE MAN card pop -> Big comical orchestral stab!
    syn.add_note_stereo(syn.synth_pizz_bass(D2, dur=1.8, vel=1.0), 79.40, pan=0.0)
    syn.add_note_stereo(syn.synth_pizz_string(D3, dur=1.5, vel=0.85), 79.40, pan=-0.2)
    syn.add_note_stereo(syn.synth_pizz_string(F3, dur=1.5, vel=0.85), 79.40, pan=0.2)
    syn.add_note_stereo(syn.synth_pizz_string(A3, dur=1.5, vel=0.85), 79.40, pan=-0.3)
    syn.add_note_stereo(syn.synth_pizz_string(C4, dur=1.5, vel=0.80), 79.40, pan=0.3)
    syn.add_note_stereo(syn.synth_bell(D6, dur=2.0, vel=0.75), 79.40, pan=0.0)
    
    # Final Grand Cadence (86.5s - 88.10s)
    # Triumphant A Major resolving chord with soft chime
    syn.add_note_stereo(syn.synth_pizz_bass(A2, dur=1.6, vel=0.9), 86.80, pan=0.0)
    syn.add_note_stereo(syn.synth_pizz_string(A3, dur=1.2, vel=0.7), 86.80, pan=-0.2)
    syn.add_note_stereo(syn.synth_pizz_string(Cs4, dur=1.2, vel=0.7), 86.80, pan=0.2)
    syn.add_note_stereo(syn.synth_pizz_string(E4, dur=1.2, vel=0.7), 86.80, pan=-0.3)
    syn.add_note_stereo(syn.synth_marimba(A5, dur=0.8, vel=0.8), 86.80, pan=0.1)
    syn.add_note_stereo(syn.synth_bell(A6, dur=1.5, vel=0.6), 86.80, pan=0.2)
    # Soft final button pluck at 87.6s
    syn.add_note_stereo(syn.synth_pizz_string(A4, dur=0.4, vel=0.75), 87.60, pan=0.0)
    syn.add_note_stereo(syn.synth_marimba(A5, dur=0.4, vel=0.75), 87.60, pan=0.0)

    # Final gentle master low-pass at 14kHz (removes ultrasonic digital artifacts)
    # and high-pass at 35Hz (cleans sub rumble)
    b_lp, a_lp = signal.butter(2, 14000.0 / (SR / 2), 'low')
    b_hp, a_hp = signal.butter(2, 35.0 / (SR / 2), 'high')
    
    out_sig = syn.output
    out_sig[:, 0] = signal.lfilter(b_hp, a_hp, signal.lfilter(b_lp, a_lp, out_sig[:, 0]))
    out_sig[:, 1] = signal.lfilter(b_hp, a_hp, signal.lfilter(b_lp, a_lp, out_sig[:, 1]))
    
    # Normalize with 1.5 dB headroom
    peak = np.max(np.abs(out_sig)) + 1e-6
    out_sig = (out_sig / peak) * 0.84
    
    dest_path = "assets/audio/music/comedy/music_comedy_adventure_score.wav"
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    int16_sig = (out_sig * 32767.0).astype(np.int16)
    wavfile.write(dest_path, SR, int16_sig)
    print(f"[✓] Complete score generated: {dest_path} (Duration: {len(out_sig)/SR:.2f}s, Peak: {peak:.3f})")
    return dest_path

if __name__ == "__main__":
    compose_full_score()
