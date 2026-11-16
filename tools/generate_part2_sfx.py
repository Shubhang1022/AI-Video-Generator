import os
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000

def save_wav(path, sig):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if sig.ndim == 1:
        sig = np.column_stack((sig, sig))
    peak = np.max(np.abs(sig)) + 1e-6
    norm = (sig / peak) * 0.88
    wavfile.write(path, SR, (norm * 32767).astype(np.int16))
    print(f"[✓] Generated {path}")

# 1. Drone Scanner Sweep (1.8s)
dur1 = 1.8
n1 = int(dur1 * SR)
t1 = np.linspace(0, dur1, n1, endpoint=False)
# Servo hum 140Hz with slight vibration
servo = 0.4 * np.sin(2 * np.pi * 140.0 * t1 + 0.3 * np.sin(2 * np.pi * 8.0 * t1))
# Laser sweep: 1200Hz down to 400Hz and back up to 800Hz
f_laser = 750.0 + 350.0 * np.cos(2 * np.pi * 1.5 * t1)
phase_laser = 2 * np.pi * np.cumsum(f_laser) / SR
laser = 0.6 * np.sin(phase_laser) * np.sin(np.pi * t1 / dur1)
drone_sig = servo + laser
save_wav("assets/audio/sfx/vehicles/drone_laser_scanner_sweep.wav", drone_sig)

# 2. Cardboard Box Hide Thud & Rustle (0.8s)
dur2 = 0.8
n2 = int(dur2 * SR)
t2 = np.linspace(0, dur2, n2, endpoint=False)
# Hollow box thud (85Hz decaying fast)
thud = np.sin(2 * np.pi * 85.0 * t2) * np.exp(-t2 * 18.0)
# Cardboard flap shuffle (filtered transient)
rustle = np.sin(2 * np.pi * 220.0 * t2) * np.exp(-t2 * 12.0) * 0.4
box_sig = thud + rustle
save_wav("assets/audio/sfx/movement/cardboard_box_hide_rustle.wav", box_sig)

# 3. ATM Keypad Secret Code (0.9s: 4 rapid beeps)
dur3 = 0.9
n3 = int(dur3 * SR)
atm_sig = np.zeros(n3)
freqs = [941, 1209, 1336, 1477]
for idx, f in enumerate(freqs):
    t_start = idx * 0.18
    s_idx = int(t_start * SR)
    l_beep = int(0.08 * SR)
    t_b = np.linspace(0, 0.08, l_beep, endpoint=False)
    beep = np.sin(2 * np.pi * f * t_b) * np.sin(np.pi * t_b / 0.08)
    atm_sig[s_idx:s_idx + l_beep] += beep
save_wav("assets/audio/sfx/ui/atm_keypad_secret_code.wav", atm_sig)

# 4. Secret Stone Door Slide (1.8s)
dur4 = 1.8
n4 = int(dur4 * SR)
t4 = np.linspace(0, dur4, n4, endpoint=False)
# Heavy stone friction rumble (60Hz modulated)
rumble = np.sin(2 * np.pi * 58.0 * t4 + 0.5 * np.sin(2 * np.pi * 12.0 * t4)) * np.sin(np.pi * t4 / dur4)
# Metallic latch click at 1.4s
click_idx = int(1.4 * SR)
click_len = int(0.05 * SR)
t_c = np.linspace(0, 0.05, click_len, endpoint=False)
click = 0.8 * np.sin(2 * np.pi * 880.0 * t_c) * np.exp(-t_c * 90.0)
door_sig = rumble
door_sig[click_idx:click_idx + click_len] += click
save_wav("assets/audio/sfx/movement/secret_stone_door_slide.wav", door_sig)

