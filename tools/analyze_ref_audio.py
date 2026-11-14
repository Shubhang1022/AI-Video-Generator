import numpy as np
from scipy.io import wavfile

sr, data = wavfile.read("references/reference_audio.wav")
if data.ndim > 1:
    data = data.mean(axis=1)
dur = len(data) / sr

print(f"Reference Audio: Sample Rate: {sr}, Channels: 1, Duration: {dur:.2f}s")

# Energy profile across time
step = int(sr * 0.5)
for i in range(0, len(data), step):
    chunk = data[i:i+step]
    rms = np.sqrt(np.mean((chunk / 32768.0)**2))
    t = i / sr
    print(f"  t={t:4.1f}s: RMS={20*np.log10(rms+1e-6):5.1f} dBFS")

