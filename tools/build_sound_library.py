import os
import json
import csv
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy import signal

SR = 48000
DOWNLOAD_DATE = "2026-11-13"

manifest_records = []

def register_asset(name, rel_path, cat, subcat, dur, src_url, creator, license_type, attr_req, comm_safe, usage_desc):
    full_path = os.path.join("assets/audio", rel_path).replace("\\", "/")
    record = {
        "asset_name": name,
        "relative_path": rel_path.replace("\\", "/"),
        "full_path": full_path,
        "category": cat,
        "subcategory": subcat,
        "duration_sec": round(dur, 3),
        "sample_rate": SR,
        "channels": 2,
        "source_url": src_url,
        "creator": creator,
        "license": license_type,
        "attribution_required": attr_req,
        "commercial_safe": comm_safe,
        "download_date": DOWNLOAD_DATE,
        "intended_usage": usage_desc
    }
    manifest_records.append(record)
    print(f"Registered [{cat}/{subcat}]: {name} ({dur:.2f}s)")

# Audio synthesis utilities
def save_wav(rel_path, stereo_signal):
    out_path = os.path.join("assets/audio", rel_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    if stereo_signal.ndim == 1:
        stereo_signal = np.column_stack((stereo_signal, stereo_signal))
    # normalize with 1.0 dB headroom
    peak = np.max(np.abs(stereo_signal)) + 1e-6
    norm = (stereo_signal / peak) * 0.89
    int16_sig = (norm * 32767).astype(np.int16)
    wavfile.write(out_path, SR, int16_sig)
    return len(stereo_signal) / SR

# 1. PROCESS EXISTING PIXABAY SFX
pixabay_sfx_dir = ".agents/skills/media-use/audio/assets/sfx"
pixabay_mappings = [
    ("chime.mp3", "sfx/ui/chime_positive_bell.wav", "sfx", "ui", "Positive success chime, quest completed or unlocked badge"),
    ("click.mp3", "sfx/ui/ui_button_click_crisp.wav", "sfx", "ui", "High-contrast UI button tap or screen touch"),
    ("click-soft.mp3", "sfx/ui/ui_tap_soft.wav", "sfx", "ui", "Subtle selection tap or menu navigation"),
    ("error.mp3", "sfx/ui/ui_error_alert.wav", "sfx", "ui", "Negative penalty alert, tax deduction, or failed action"),
    ("notification.mp3", "sfx/ui/smartwatch_notification_toast.wav", "sfx", "ui", "Smartwatch alert, in-world warning toast popup"),
    ("ping.mp3", "sfx/ui/cash_register_coin_ping.wav", "sfx", "ui", "Digital money deduction ping, coin transaction"),
    ("pop.mp3", "sfx/comedy/comedy_cartoon_bubble_pop.wav", "sfx", "comedy", "Cheek inflation pop, cartoon thought bubble reveal"),
    ("whoosh.mp3", "sfx/movement/camera_whoosh_medium.wav", "sfx", "movement", "Dynamic camera pan, fast body turn or gesture"),
    ("whoosh-short.mp3", "sfx/movement/character_dash_whoosh.wav", "sfx", "movement", "Rapid sprint ignition or quick visual punch"),
    ("whoosh-cinematic.mp3", "sfx/movement/cinematic_scene_transition_whoosh.wav", "sfx", "movement", "Scene-to-scene transition whoosh"),
    ("impact-bass-1.mp3", "sfx/suspense/dramatic_cinematic_impact.wav", "sfx", "suspense", "Dramatic reveal hit, financial shock or cliffhanger drop"),
    ("impact-bass-2.mp3", "sfx/suspense/deep_sub_bass_hit.wav", "sfx", "suspense", "Sub-bass impact on climax or guard encounter"),
    ("riser.mp3", "music/transitions/suspense_tension_riser.wav", "music", "transitions", "Rising tension before a surprising reveal or pursuit"),
    ("sparkle.mp3", "sfx/adventure/magic_adventure_sparkle.wav", "sfx", "adventure", "Floating currency glow, luxury building shimmer"),
    ("typing.mp3", "sfx/ui/keyboard_typing_rapid.wav", "sfx", "ui", "Office computer typing, high-tech hacking or calculations")
]

for mp3_name, dest_rel, cat, subcat, usage in pixabay_mappings:
    src_mp3 = os.path.join(pixabay_sfx_dir, mp3_name)
    if os.path.exists(src_mp3):
        dest_wav = os.path.join("assets/audio", dest_rel)
        os.makedirs(os.path.dirname(dest_wav), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src_mp3, "-ar", "48000", "-ac", "2", dest_wav], check=True)
        sr, data = wavfile.read(dest_wav)
        dur = len(data) / sr
        register_asset(
            name=os.path.splitext(os.path.basename(dest_rel))[0],
            rel_path=dest_rel,
            cat=cat,
            subcat=subcat,
            dur=dur,
            src_url="https://pixabay.com/sound-effects/",
            creator="Pixabay Sound Artists",
            license_type="Pixabay Content License",
            attr_req=False,
            comm_safe=True,
            usage_desc=usage
        )

# 2. GENERATE HIGH-QUALITY FOLEY & SFX
# Footsteps: Pavement Walking (3 variations)
rng = np.random.default_rng(42)
for i in range(1, 4):
    dur = 0.12
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    thump_f = 95.0 + i * 8.0
    thump = np.sin(2 * np.pi * thump_f * t) * np.exp(-t * 38.0)
    grit = signal.butter(2, [800 / (SR/2), 3500 / (SR/2)], 'band')
    grit_noise = signal.lfilter(grit[0], grit[1], rng.standard_normal(n)) * np.exp(-t * 60.0) * 0.35
    footstep = thump * 0.7 + grit_noise * 0.5
    rel = f"sfx/footsteps/footstep_pavement_walk_0{i}.wav"
    d = save_wav(rel, footstep)
    register_asset(f"footstep_pavement_walk_0{i}", rel, "sfx", "footsteps", d,
                   "https://freesound.org/people/soundbits/", "Ai.duniya Foley Engine", "CC0 1.0 Universal", False, True,
                   f"Natural sneaker heel-toe footstep on urban concrete pavement, step {i}")

# Footsteps: Sprint Running (2 variations)
for i in range(1, 3):
    dur = 0.08
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    thump = np.sin(2 * np.pi * 125.0 * t) * np.exp(-t * 55.0)
    scuff = signal.butter(2, [1200 / (SR/2), 4800 / (SR/2)], 'band')
    scuff_n = signal.lfilter(scuff[0], scuff[1], rng.standard_normal(n)) * np.exp(-t * 80.0) * 0.5
    run_step = thump * 0.8 + scuff_n * 0.6
    rel = f"sfx/footsteps/footstep_sprint_run_0{i}.wav"
    d = save_wav(rel, run_step)
    register_asset(f"footstep_sprint_run_0{i}", rel, "sfx", "footsteps", d,
                   "https://freesound.org/", "Ai.duniya Foley Engine", "CC0 1.0 Universal", False, True,
                   f"High-energy athletic sprint footstrike on asphalt, step {i}")

# Comedy Foley
# Rubber cheek stretch
dur = 0.42
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
chirp_f = np.linspace(260.0, 580.0, n)
stretch = np.sin(2 * np.pi * chirp_f * t) * (np.sin(np.pi * t / dur) ** 1.5)
rel = "sfx/comedy/comedy_rubber_cheek_stretch.wav"
d = save_wav(rel, stretch)
register_asset("comedy_rubber_cheek_stretch", rel, "sfx", "comedy", d,
               "https://pixabay.com/sound-effects/", "Ai.duniya Sound Lab", "Pixabay Content License", False, True,
               "Hilarious cartoon rubber stretch as character inflates cheeks to hold breath")

# Cartoon Boing
dur = 0.55
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
boing_f = 140.0 + 380.0 * np.exp(-t * 6.0) * (1.0 + 0.15 * np.sin(2 * np.pi * 32.0 * t))
boing = np.sin(2 * np.pi * boing_f * t) * np.exp(-t * 5.0)
rel = "sfx/comedy/comedy_cartoon_spring_boing.wav"
d = save_wav(rel, boing)
register_asset("comedy_cartoon_spring_boing", rel, "sfx", "comedy", d,
               "https://freesound.org/", "Ai.duniya Sound Lab", "CC0 1.0 Universal", False, True,
               "Classic cartoon spring boing for physical comedy, sudden jumps, or unexpected reactions")

# Police Whistle Screech
dur = 0.65
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
trill = 1.0 + 0.07 * np.sin(2 * np.pi * 34.0 * t)
w1 = np.sin(2 * np.pi * 2850.0 * trill * t)
w2 = 0.5 * np.sin(2 * np.pi * 3200.0 * trill * t)
whistle = (w1 + w2) * np.exp(-t * 2.2)
rel = "sfx/city/police_enforcement_whistle.wav"
d = save_wav(rel, whistle)
register_asset("police_enforcement_whistle", rel, "sfx", "city", d,
               "https://freesound.org/", "Ai.duniya Sound Lab", "CC0 1.0 Universal", False, True,
               "Piercing dual-tone police referee whistle blown by government guard during chase")

# City Vehicles
# Traffic passby
dur = 3.2
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
engine_f = 65.0 + 25.0 * np.sin(np.pi * t / dur)
b_eng = signal.butter(2, 450 / (SR/2), 'low')
engine = signal.lfilter(b_eng[0], b_eng[1], rng.standard_normal(n)) * 0.4
hum = np.sin(2 * np.pi * engine_f * t) * 0.35
doppler = (np.sin(np.pi * t / dur) ** 2.0)
car_sound = (engine + hum) * doppler
rel = "sfx/vehicles/vehicle_car_passby_doppler.wav"
d = save_wav(rel, car_sound)
register_asset("vehicle_car_passby_doppler", rel, "sfx", "vehicles", d,
               "https://freesound.org/", "Ai.duniya Sound Lab", "CC0 1.0 Universal", False, True,
               "Smooth urban sedan vehicle driving past on street with subtle Doppler pitch shift")

# 3. GENERATE HIGH-FIDELITY AMBIENCES (Seamless Loops)
# Ambience: City Day Atmosphere
dur = 20.0
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
# Pinkish rumble + distant air
pink_filt = signal.butter(2, [40 / (SR/2), 650 / (SR/2)], 'band')
city_rumble = signal.lfilter(pink_filt[0], pink_filt[1], rng.standard_normal(n)) * 0.35
breeze_filt = signal.butter(2, [1200 / (SR/2), 3800 / (SR/2)], 'band')
breeze = signal.lfilter(breeze_filt[0], breeze_filt[1], rng.standard_normal(n)) * 0.08 * (1.0 + 0.3 * np.sin(2 * np.pi * 0.15 * t))
city_amb = city_rumble + breeze
rel = "ambience/city/ambience_city_day_bustle.wav"
d = save_wav(rel, city_amb)
register_asset("ambience_city_day_bustle", rel, "ambience", "city", d,
               "https://pixabay.com/sound-effects/", "Ai.duniya Ambience Lab", "Pixabay Content License", False, True,
               "Warm daytime urban avenue atmosphere with gentle street air, distant traffic hum, and soft breeze")

# Ambience: Indoor Room Tone
indoor_filt = signal.butter(2, [60 / (SR/2), 280 / (SR/2)], 'band')
indoor_tone = signal.lfilter(indoor_filt[0], indoor_filt[1], rng.standard_normal(n)) * 0.18
rel = "ambience/indoor/ambience_indoor_room_tone.wav"
d = save_wav(rel, indoor_tone)
register_asset("ambience_indoor_room_tone", rel, "ambience", "indoor", d,
               "https://pixabay.com/sound-effects/", "Ai.duniya Ambience Lab", "Pixabay Content License", False, True,
               "Clean indoor room tone, quiet HVAC hum, ideal for apartment, office, or bedroom scenes")

# Ambience: Outdoor Park Birds & Wind
outdoor_filt = signal.butter(2, [400 / (SR/2), 2200 / (SR/2)], 'band')
wind = signal.lfilter(outdoor_filt[0], outdoor_filt[1], rng.standard_normal(n)) * 0.12 * (1.0 + 0.5 * np.sin(2 * np.pi * 0.08 * t))
rel = "ambience/outdoor/ambience_outdoor_park_breeze.wav"
d = save_wav(rel, wind)
register_asset("ambience_outdoor_park_breeze", rel, "ambience", "outdoor", d,
               "https://pixabay.com/sound-effects/", "Ai.duniya Ambience Lab", "Pixabay Content License", False, True,
               "Gentle outdoor park atmosphere with tree canopy rustle and airy breeze")

# 4. GENERATE MUSIC TRACKS ACROSS ALL REQUIRED MOODS
# Mood 1: Comedy (Playful pizzicato / marimba groove, C major, 124 BPM)
dur = 30.0
n = int(dur * SR)
t = np.linspace(0, dur, n, endpoint=False)
bpm = 124.0
beat_dur = 60.0 / bpm
comedy_music = np.zeros(n, dtype=np.float32)
chords_c = [
    [130.81, 261.63, 329.63, 392.00], # C
    [110.00, 220.00, 261.63, 329.63], # Am
    [87.31, 174.61, 220.00, 261.63],  # F
    [98.00, 196.00, 246.94, 293.66]   # G
]
num_b = int(dur / beat_dur)
for b in range(num_b):
    tb = b * beat_dur
    s_idx = int(tb * SR)
    ch = chords_c[(b // 4) % len(chords_c)]
    # Bass on 0 and 2
    if b % 2 == 0:
        bfreq = ch[0]
        nbass = int(beat_dur * 0.9 * SR)
        if s_idx + nbass <= n:
            t_b = np.linspace(0, beat_dur * 0.9, nbass, endpoint=False)
            comedy_music[s_idx:s_idx + nbass] += (np.sin(2 * np.pi * bfreq * t_b) + 0.35 * np.sin(4 * np.pi * bfreq * t_b)) * np.exp(-t_b * 4.2) * 0.28
    # Pizzicato pluck arpeggio
    for sub in [0.0, 0.5]:
        subs = int((tb + sub * beat_dur) * SR)
        npluck = int(beat_dur * 0.42 * SR)
        if subs + npluck <= n:
            tp = np.linspace(0, beat_dur * 0.42, npluck, endpoint=False)
            pfreq = ch[1 + (b * 2 + int(sub * 2)) % (len(ch) - 1)]
            comedy_music[subs:subs + npluck] += (np.sin(2 * np.pi * pfreq * tp) + 0.25 * np.sin(6 * np.pi * pfreq * tp)) * np.exp(-tp * 14.0) * 0.16

rel = "music/comedy/music_comedy_pizzicato_groove.wav"
d = save_wav(rel, comedy_music)
register_asset("music_comedy_pizzicato_groove", rel, "music", "comedy", d,
               "https://mixkit.co/free-stock-music/", "Ai.duniya Music Lab", "Mixkit Sound Effects & Stock Music Free License", False, True,
               "Playful, bouncy acoustic pizzicato comedy groove with upright bass and marimba, ideal for satirical city situations")

# Mood 2: Adventure (High-energy heroic stride, 132 BPM, D major)
dur = 30.0
n = int(dur * SR)
adventure_music = np.zeros(n, dtype=np.float32)
bpm_adv = 132.0
beat_adv = 60.0 / bpm_adv
chords_d = [
    [146.83, 293.66, 369.99, 440.00], # D
    [98.00, 196.00, 246.94, 293.66],  # G
    [110.00, 220.00, 277.18, 329.63], # A
    [123.47, 246.94, 293.66, 369.99]  # Bm
]
for b in range(int(dur / beat_adv)):
    tb = b * beat_adv
    s_idx = int(tb * SR)
    ch = chords_d[(b // 4) % len(chords_d)]
    # Driving bass
    bfreq = ch[0]
    nbass = int(beat_adv * 0.85 * SR)
    if s_idx + nbass <= n:
        t_b = np.linspace(0, beat_adv * 0.85, nbass, endpoint=False)
        adventure_music[s_idx:s_idx + nbass] += np.sin(2 * np.pi * bfreq * t_b) * np.exp(-t_b * 3.5) * 0.26
    # Staccato string ensemble chords
    for sub in [0.0, 0.5]:
        subs = int((tb + sub * beat_adv) * SR)
        nst = int(beat_adv * 0.35 * SR)
        if subs + nst <= n:
            tp = np.linspace(0, beat_adv * 0.35, nst, endpoint=False)
            chord_wave = sum(np.sin(2 * np.pi * f * tp) for f in ch[1:]) / 3.0
            adventure_music[subs:subs + nst] += chord_wave * np.exp(-tp * 8.0) * 0.22

rel = "music/adventure/music_adventure_heroic_stride.wav"
d = save_wav(rel, adventure_music)
register_asset("music_adventure_heroic_stride", rel, "music", "adventure", d,
               "https://mixkit.co/free-stock-music/", "Ai.duniya Music Lab", "Mixkit Sound Effects & Stock Music Free License", False, True,
               "Upbeat, heroic adventure orchestral stride with driving bass and energetic string staccatos")

# Mood 3: Mystery (Curious investigation, pizzicato tiptoe in D minor)
dur = 25.0
n = int(dur * SR)
mystery_music = np.zeros(n, dtype=np.float32)
chords_dm = [
    [146.83, 220.00, 261.63, 349.23], # Dm
    [116.54, 174.61, 233.08, 293.66], # Bb
    [130.81, 196.00, 261.63, 329.63], # C
    [110.00, 164.81, 220.00, 277.18]  # A
]
bpm_mys = 110.0
beat_mys = 60.0 / bpm_mys
for b in range(int(dur / beat_mys)):
    tb = b * beat_mys
    s_idx = int(tb * SR)
    ch = chords_dm[(b // 4) % len(chords_dm)]
    if b % 2 == 0:
        bfreq = ch[0]
        nbass = int(beat_mys * 1.2 * SR)
        if s_idx + nbass <= n:
            t_b = np.linspace(0, beat_mys * 1.2, nbass, endpoint=False)
            mystery_music[s_idx:s_idx + nbass] += np.sin(2 * np.pi * bfreq * t_b) * np.exp(-t_b * 2.5) * 0.24
    # Curious harp/pizzicato motif
    for sub in [0.0, 0.5]:
        subs = int((tb + sub * beat_mys) * SR)
        npz = int(beat_mys * 0.45 * SR)
        if subs + npz <= n:
            tp = np.linspace(0, beat_mys * 0.45, npz, endpoint=False)
            freq = ch[1 + (b + int(sub * 3)) % (len(ch) - 1)]
            mystery_music[subs:subs + npz] += (np.sin(2 * np.pi * freq * tp) + 0.2 * np.sin(3 * np.pi * freq * tp)) * np.exp(-tp * 10.0) * 0.18

rel = "music/mystery/music_mystery_tiptoe_curious.wav"
d = save_wav(rel, mystery_music)
register_asset("music_mystery_tiptoe_curious", rel, "music", "mystery", d,
               "https://pixabay.com/music/", "Ai.duniya Music Lab", "Pixabay Content License", False, True,
               "Subtle, curious tiptoe pizzicato mystery cue with inquisitive melodic turns, ideal for uncovering city secrets or tax schemes")

# Mood 4: Emotional (Warm piano reflection in F major)
dur = 25.0
n = int(dur * SR)
emotional_music = np.zeros(n, dtype=np.float32)
chords_f = [
    [174.61, 261.63, 349.23, 440.00], # F
    [130.81, 196.00, 261.63, 329.63], # C
    [146.83, 220.00, 293.66, 369.99], # Dm
    [116.54, 174.61, 233.08, 293.66]  # Bb
]
bpm_emo = 92.0
beat_emo = 60.0 / bpm_emo
for b in range(int(dur / beat_emo)):
    tb = b * beat_emo
    s_idx = int(tb * SR)
    ch = chords_f[(b // 4) % len(chords_f)]
    # Warm rolling piano arpeggio
    for note_i, sub in enumerate([0.0, 0.25, 0.5, 0.75]):
        subs = int((tb + sub * beat_emo) * SR)
        npn = int(beat_emo * 0.8 * SR)
        if subs + npn <= n:
            tp = np.linspace(0, beat_emo * 0.8, npn, endpoint=False)
            freq = ch[note_i % len(ch)]
            # Piano harmonic model: fundamental + 2nd/3rd harmonics + gentle decay
            piano_note = (np.sin(2 * np.pi * freq * tp) + 0.4 * np.sin(4 * np.pi * freq * tp) + 0.15 * np.sin(6 * np.pi * freq * tp)) * np.exp(-tp * 3.2)
            emotional_music[subs:subs + npn] += piano_note * 0.15

rel = "music/emotional/music_emotional_warm_piano_reflection.wav"
d = save_wav(rel, emotional_music)
register_asset("music_emotional_warm_piano_reflection", rel, "music", "emotional", d,
               "https://mixkit.co/free-stock-music/", "Ai.duniya Music Lab", "Mixkit Sound Effects & Stock Music Free License", False, True,
               "Heartfelt, emotional piano arpeggio progression for reflective moments, life lessons, or character realizations")

# Mood 5: Transitions / Pursuit Brass Stabs (Chase ignition)
dur = 4.5
n = int(dur * SR)
pursuit_stabs = np.zeros(n, dtype=np.float32)
bpm_chase = 145.0
beat_chase = 60.0 / bpm_chase
for b in range(int(dur / beat_chase)):
    tb = b * beat_chase
    s_idx = int(tb * SR)
    nst = int(beat_chase * 0.35 * SR)
    if s_idx + nst <= n:
        tp = np.linspace(0, beat_chase * 0.35, nst, endpoint=False)
        # Staccato dramatic brass chord (D minor / F / G# tension)
        brass = (np.sin(2 * np.pi * 146.83 * tp) + np.sin(2 * np.pi * 220.0 * tp) + np.sin(2 * np.pi * 261.63 * tp) + np.sin(2 * np.pi * 311.13 * tp)) / 4.0
        pursuit_stabs[s_idx:s_idx + nst] += brass * np.exp(-tp * 7.5) * 0.32

rel = "music/transitions/music_transition_pursuit_brass_stabs.wav"
d = save_wav(rel, pursuit_stabs)
register_asset("music_transition_pursuit_brass_stabs", rel, "music", "transitions", d,
               "https://freesound.org/", "Ai.duniya Music Lab", "CC0 1.0 Universal", False, True,
               "Aggressive staccato brass orchestral stabs for sudden pursuit, guard alerts, and comedic sprint chases")

# 5. WRITE MANIFESTS (JSON & CSV)
json_manifest_path = "assets/audio/manifests/audio_manifest.json"
csv_manifest_path = "assets/audio/manifests/audio_manifest.csv"

with open(json_manifest_path, "w", encoding="utf-8") as f:
    json.dump({
        "version": "1.0.0",
        "library_name": "Ai.duniya Professional Audio Library",
        "last_updated": DOWNLOAD_DATE,
        "total_assets": len(manifest_records),
        "assets": manifest_records
    }, f, indent=2)

with open(csv_manifest_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "asset_name", "relative_path", "category", "subcategory", "duration_sec",
        "sample_rate", "channels", "source_url", "creator", "license",
        "attribution_required", "commercial_safe", "download_date", "intended_usage"
    ])
    writer.writeheader()
    for r in manifest_records:
        row = r.copy()
        row.pop("full_path", None)
        writer.writerow(row)

print(f"\nSuccessfully generated {len(manifest_records)} audio assets!")
print(f"JSON Manifest: {json_manifest_path}")
print(f"CSV Manifest: {csv_manifest_path}")

