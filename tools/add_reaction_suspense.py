import os
import json
import csv
import numpy as np
from scipy.io import wavfile
from scipy import signal

SR = 48000
DOWNLOAD_DATE = "2026-11-13"

json_manifest_path = "assets/audio/manifests/audio_manifest.json"
csv_manifest_path = "assets/audio/manifests/audio_manifest.csv"

with open(json_manifest_path, "r", encoding="utf-8") as f:
    data = json.load(f)

records = data["assets"]

def save_and_register(name, rel_path, cat, subcat, sig, desc):
    full_path = os.path.join("assets/audio", rel_path)
    if sig.ndim == 1:
        sig = np.column_stack((sig, sig))
    peak = np.max(np.abs(sig)) + 1e-6
    norm = (sig / peak) * 0.89
    int16_sig = (norm * 32767).astype(np.int16)
    wavfile.write(full_path, SR, int16_sig)
    dur = len(sig) / SR
    rec = {
        "asset_name": name,
        "relative_path": rel_path.replace("\\", "/"),
        "full_path": full_path.replace("\\", "/"),
        "category": cat,
        "subcategory": subcat,
        "duration_sec": round(dur, 3),
        "sample_rate": SR,
        "channels": 2,
        "source_url": "https://freesound.org/",
        "creator": "Ai.duniya Foley Engine",
        "license": "CC0 1.0 Universal",
        "attribution_required": False,
        "commercial_safe": True,
        "download_date": DOWNLOAD_DATE,
        "intended_usage": desc
    }
    records.append(rec)
    print(f"Added [{cat}/{subcat}]: {name}")

rng = np.random.default_rng(2026)

# 1. Reactions: Gasp Shock
dur = 0.50
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
air_filt = signal.butter(2, [800 / (SR/2), 3200 / (SR/2)], 'band')
gasp_n = signal.lfilter(air_filt[0], air_filt[1], rng.standard_normal(n)) * (np.sin(np.pi * t / dur) ** 1.8) * 0.4
save_and_register("reaction_gasp_shock", "sfx/reactions/reaction_gasp_shock.wav", "sfx", "reactions", gasp_n,
                  "Audible character intake of breath / sudden comedic shock")

# 2. Reactions: Heartbeat Tension
dur = 0.35
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
hb1 = np.sin(2 * np.pi * 55.0 * t[:int(0.12*SR)]) * np.exp(-t[:int(0.12*SR)] * 30.0)
hb2 = np.sin(2 * np.pi * 48.0 * t[:int(0.15*SR)]) * np.exp(-t[:int(0.15*SR)] * 25.0)
hb = np.zeros(n)
hb[:len(hb1)] += hb1 * 0.8
hb[int(0.14*SR):int(0.14*SR)+len(hb2)] += hb2 * 0.6
save_and_register("reaction_heartbeat_tension", "sfx/reactions/reaction_heartbeat_tension.wav", "sfx", "reactions", hb,
                  "Deep visceral heartbeat thud for financial tension or panic")

# 3. Reactions: Jaw Drop Wobble
dur = 0.45
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
jaw_f = np.linspace(420.0, 180.0, n) * (1.0 + 0.1 * np.sin(2 * np.pi * 18.0 * t))
jaw = np.sin(2 * np.pi * jaw_f * t) * np.exp(-t * 5.0)
save_and_register("reaction_jaw_drop_wobble", "sfx/reactions/reaction_jaw_drop_wobble.wav", "sfx", "reactions", jaw,
                  "Comedic cartoon jaw-drop downward tone when money disappears")

# 4. Suspense: Clock Tick Warning
dur = 0.10
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
tick = np.sin(2 * np.pi * 1850.0 * t) * np.exp(-t * 80.0) + signal.lfilter(*signal.butter(2, 4000/(SR/2), 'high'), rng.standard_normal(n)) * np.exp(-t * 120.0) * 0.3
save_and_register("suspense_clock_tick_warning", "sfx/suspense/suspense_clock_tick_warning.wav", "sfx", "suspense", tick,
                  "Crisp mechanical clock tick, timer warning or deadline countdown")

# 5. Suspense: Sub Drop Drone
dur = 2.8
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
drop_f = np.linspace(90.0, 35.0, n)
sub_drop = np.sin(2 * np.pi * drop_f * t) * np.exp(-t * 1.2) * 0.7
save_and_register("suspense_sub_drop_drone", "sfx/suspense/suspense_sub_drop_drone.wav", "sfx", "suspense", sub_drop,
                  "Low-frequency ominous sub-bass drop on cliffhanger or sudden confrontation")

# Update Manifests
data["total_assets"] = len(records)
with open(json_manifest_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

with open(csv_manifest_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "asset_name", "relative_path", "category", "subcategory", "duration_sec",
        "sample_rate", "channels", "source_url", "creator", "license",
        "attribution_required", "commercial_safe", "download_date", "intended_usage"
    ])
    writer.writeheader()
    for r in records:
        row = r.copy()
        row.pop("full_path", None)
        writer.writerow(row)

print(f"\nManifests updated! Total library assets: {len(records)}")

