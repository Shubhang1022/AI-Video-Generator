import numpy as np
from scipy.io import wavfile
import subprocess
import os

os.makedirs('Output/doc', exist_ok=True)
os.makedirs('projects/baseline-test-rev02/data', exist_ok=True)

sr = 48000
total_dur = 20.0
total_samples = int(total_dur * sr)

# 1. LOAD NARRATION (Candidate 4 - Christopher Engaging)
narration_src = "auditions/narration_rev02/cand4_christopher_engaging.wav"
sr_n, narr_raw = wavfile.read(narration_src)
if narr_raw.ndim > 1: narr_raw = narr_raw.mean(axis=1)
narr_f = narr_raw.astype(np.float32) / 32768.0

# Place narration into 20.0s canvas
narration_20s = np.zeros(total_samples, dtype=np.float32)
narr_len = min(len(narr_f), total_samples)
narration_20s[:narr_len] = narr_f[:narr_len]

# High-pass filter narration at 80Hz to clean up low-end rumble
# Simple 1-pole high-pass: y[n] = x[n] - x[n-1] + alpha * y[n-1]
fc = 80.0
rc = 1.0 / (2 * np.pi * fc)
dt = 1.0 / sr
alpha = rc / (rc + dt)
narr_hp = np.zeros_like(narration_20s)
for i in range(1, len(narration_20s)):
    narr_hp[i] = alpha * (narr_hp[i-1] + narration_20s[i] - narration_20s[i-1])

# Export Narration-Only WAV
narr_peak = np.max(np.abs(narr_hp)) + 1e-6
narr_norm = (narr_hp / narr_peak) * 0.88
narr_int16 = (narr_norm * 32767).astype(np.int16)
raw_narr_path = "projects/baseline-test-rev02/data/raw_narration.wav"
wavfile.write(raw_narr_path, sr, narr_int16)

# Normalize narration to -15.0 LUFS
subprocess.run([
    "ffmpeg", "-v", "error", "-y",
    "-i", raw_narr_path,
    "-af", "loudnorm=I=-15.0:LRA=7.0:TP=-1.0",
    "Output/doc/ai_duniya_narration_rev02.wav"
], check=True)
print("Delivered: Output/doc/ai_duniya_narration_rev02.wav")

# 2. CREATE AMBIENCE (Warm city breeze, gentle urban atmosphere)
np.random.seed(101)
white_noise = np.random.normal(0, 0.02, total_samples)
# Filter noise to warm low-mid rumble
b_box = np.ones(120) / 120.0
ambience = np.convolve(white_noise, b_box, mode='same') * 0.18

# 3. CREATE LIGHT, PLAYFUL ADVENTURE-COMEDY MUSIC
# Progression: C major (C - Am - F - G) at 124 BPM
# Up to 16.5s: playful pizzicato / marimba bounce with acoustic bass
# 16.5s - 20.0s: energetic pursuit brass staccato & fast running tempo
bpm = 124.0
beat_dur = 60.0 / bpm
music = np.zeros(total_samples, dtype=np.float32)

# Acoustic pizzicato / marimba chord roots and notes
# C (261.6, 329.6, 392.0), Am (220.0, 261.6, 329.6), F (174.6, 220.0, 261.6), G (196.0, 246.9, 293.7)
chords = [
    [130.81, 261.63, 329.63, 392.00], # C3, C4, E4, G4
    [110.00, 220.00, 261.63, 329.63], # A2, A3, C4, E4
    [87.31, 174.61, 220.00, 261.63],  # F2, F3, A3, C4
    [98.00, 196.00, 246.94, 293.66]   # G2, G3, B3, D4
]

num_beats = int(total_dur / beat_dur)
for b in range(num_beats):
    t_beat = b * beat_dur
    s_idx = int(t_beat * sr)
    chord_idx = (b // 4) % len(chords)
    chord = chords[chord_idx]
    
    if t_beat < 16.2:
        # PLAYFUL COMEDY BOUNCE
        # 1. Bass note on downbeats 0 and 2
        if b % 2 == 0:
            bass_freq = chord[0]
            dur_bass = beat_dur * 0.95
            n_bass = int(dur_bass * sr)
            if s_idx + n_bass <= total_samples:
                tb = np.linspace(0, dur_bass, n_bass, endpoint=False)
                # Upright bass: fundamental + 2nd harmonic + warm decay
                bass_wave = (np.sin(2 * np.pi * bass_freq * tb) + 0.4 * np.sin(4 * np.pi * bass_freq * tb)) * np.exp(-tb * 4.5)
                music[s_idx:s_idx + n_bass] += bass_wave * 0.22
        
        # 2. Pizzicato / Marimba arpeggio on eighth notes
        for sub in [0.0, 0.5]:
            sub_s = int((t_beat + sub * beat_dur) * sr)
            note_freq = chord[1 + ((b * 2 + int(sub * 2)) % (len(chord) - 1))]
            dur_pizz = beat_dur * 0.4
            n_pizz = int(dur_pizz * sr)
            if sub_s + n_pizz <= total_samples:
                tp = np.linspace(0, dur_pizz, n_pizz, endpoint=False)
                # Pluck sound: exponential decay with wooden attack
                pluck_wave = (np.sin(2 * np.pi * note_freq * tp) + 0.25 * np.sin(6 * np.pi * note_freq * tp)) * np.exp(-tp * 14.0)
                music[sub_s:sub_s + n_pizz] += pluck_wave * 0.14
    else:
        # CHASE ESCALATION (16.2s - 20.0s)
        # Fast double-time pursuit stabs!
        for sub in [0.0, 0.25, 0.5, 0.75]:
            sub_s = int((t_beat + sub * beat_dur) * sr)
            dur_stab = beat_dur * 0.22
            n_stab = int(dur_stab * sr)
            if sub_s + n_stab <= total_samples:
                t_stab = np.linspace(0, dur_stab, n_stab, endpoint=False)
                # Brass staccato chord: F minor / D dim tension
                stab = (np.sin(2 * np.pi * 174.6 * t_stab) + np.sin(2 * np.pi * 207.6 * t_stab) + np.sin(2 * np.pi * 261.6 * t_stab)) * np.exp(-t_stab * 9.0)
                music[sub_s:sub_s + n_stab] += stab * 0.20

# 4. SOUND EFFECTS (Natural, brief, non-repetitive foley)
sfx = np.zeros(total_samples, dtype=np.float32)

def add_tone(start_t, dur, f, shape='sine', vol=0.18):
    s = int(start_t * sr); n = int(dur * sr)
    if s + n > total_samples: return
    t = np.linspace(0, dur, n, endpoint=False)
    if shape == 'sine':
        wave = np.sin(2 * np.pi * f * t)
    elif shape == 'triangle':
        wave = 2 * np.abs(2 * (t * f - np.floor(t * f + 0.5))) - 1
    elif shape == 'chirp':
        f_inst = np.linspace(f, f * 0.6, n)
        wave = np.sin(2 * np.pi * f_inst * t)
    env = np.exp(-t * (6.0 / dur))
    sfx[s:s+n] += wave * env * vol

# Walking footsteps (soft shoe taps on pavement)
for t_step in [0.4, 0.9, 1.4, 1.9, 2.5, 3.1, 3.7]:
    add_tone(t_step, 0.08, 95.0, shape='sine', vol=0.08)

# Smartwatch notification chime at 6.8s (pleasant sci-fi ascending two-tone)
add_tone(6.80, 0.18, 1046.5, shape='sine', vol=0.15) # C6
add_tone(6.92, 0.25, 1318.5, shape='sine', vol=0.18) # E6

# Money deduction sound at 8.2s (crisp descending cash register digital UI tap)
add_tone(8.20, 0.12, 880.0, shape='triangle', vol=0.16)
add_tone(8.30, 0.20, 659.2, shape='sine', vol=0.14)

# Breath-holding cheek inflation squeak at 11.2s (funny cartoon rubber stretch)
add_tone(11.20, 0.35, 420.0, shape='chirp', vol=0.15)

# Police whistle screech at 16.5s as Guard spots him!
whistle_s = int(16.55 * sr)
whistle_dur = 0.55
n_whistle = int(whistle_dur * sr)
if whistle_s + n_whistle <= total_samples:
    tw = np.linspace(0, whistle_dur, n_whistle, endpoint=False)
    # Whistle: dual high frequency with trill modulation
    trill = 1.0 + 0.08 * np.sin(2 * np.pi * 32.0 * tw)
    w_sound = (np.sin(2 * np.pi * 2800.0 * trill * tw) + 0.5 * np.sin(2 * np.pi * 3150.0 * trill * tw)) * np.exp(-tw * 2.5)
    sfx[whistle_s:whistle_s + n_whistle] += w_sound * 0.24

# Rapid sprint footsteps (16.8s - 20.0s)
for t_run in np.arange(16.8, 20.0, 0.22):
    add_tone(t_run, 0.06, 120.0, shape='sine', vol=0.14)

# 5. DYNAMIC SIDECHAIN DUCKING OF MUSIC DURING DIALOGUE
# Detect speech envelope
speech_env = np.abs(narration_20s)
smooth_kernel = np.ones(int(0.20 * sr)) / int(0.20 * sr)
speech_smooth = np.convolve(speech_env, smooth_kernel, mode='same')
# When speech is active (> 0.02), duck music by -6.5 dB (multiply by ~0.47)
duck_factor = np.clip(1.0 - (speech_smooth * 2.4), 0.44, 1.0)
ducked_music = music * duck_factor

# 6. STEREO MASTERING & BALANCE
left = narration_20s * 0.90 + ducked_music * 0.55 + sfx * 0.50 + ambience * 0.40
right = narration_20s * 0.90 + ducked_music * 0.55 + sfx * 0.50 + ambience * 0.40

# Prevent clipping
master_peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-4)
left = (left / master_peak) * 0.89
right = (right / master_peak) * 0.89

stereo = np.column_stack((left, right))
stereo_int16 = (stereo * 32767).astype(np.int16)

raw_mix_path = "projects/baseline-test-rev02/data/raw_mix.wav"
wavfile.write(raw_mix_path, sr, stereo_int16)

# Normalize Final Mixed WAV to broadcast standard -14.0 LUFS
subprocess.run([
    "ffmpeg", "-v", "error", "-y",
    "-i", raw_mix_path,
    "-af", "loudnorm=I=-14.0:LRA=7.0:TP=-1.0",
    "Output/doc/ai_duniya_mix_rev02.wav"
], check=True)
print("Delivered: Output/doc/ai_duniya_mix_rev02.wav")

# Also copy into projects/baseline-test-rev02/data/mix.wav for capture.mjs!
subprocess.run([
    "ffmpeg", "-v", "error", "-y",
    "-i", "Output/doc/ai_duniya_mix_rev02.wav",
    "projects/baseline-test-rev02/data/mix.wav"
], check=True)
print("Copied to projects/baseline-test-rev02/data/mix.wav")

