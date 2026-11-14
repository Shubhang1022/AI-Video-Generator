import numpy as np
from scipy.io import wavfile
import os

candidates = [
    'cand1_guy_conversational',
    'cand2_andrew_storyteller',
    'cand3_brian_expressive',
    'cand4_christopher_engaging'
]

for c in candidates:
    sr, data = wavfile.read(f"auditions/narration_rev02/{c}.wav")
    data = data.astype(np.float32) / 32768.0
    
    # Calculate energy dynamics
    frame_len = int(sr * 0.05)
    energies = [np.sqrt(np.mean(data[i:i+frame_len]**2)) for i in range(0, len(data)-frame_len, frame_len)]
    energies = np.array(energies)
    active = energies[energies > 0.01]
    
    dynamic_range_db = 20 * np.log10(np.percentile(active, 95) / (np.percentile(active, 10) + 1e-6))
    std_energy = np.std(active)
    
    print(f"[{c}] Active Frames: {len(active)} | Dynamic Range: {dynamic_range_db:.1f} dB | Energy Std: {std_energy:.4f}")

