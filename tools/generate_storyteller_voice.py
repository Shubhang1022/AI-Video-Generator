import asyncio
import os
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
import edge_tts

OUT_DIR = Path("Output/doc/voice_direction")
OUT_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR = Path("projects/zero-dollar-city-p3/data/temp_voice")
TEMP_DIR.mkdir(parents=True, exist_ok=True)

SR = 48000

# 5 Core Emotional Modes as mandated by the Voice Direction:
MODES = [
    {
        "id": "01_normal_storytelling",
        "title": "1. Normal Storytelling (Confident, lively, friendly)",
        "text": "Imagine waking up in a city where even breathing costs money. Sounds ridiculous, right? Well, that's exactly where Alex found himself on a regular Monday morning.",
        "rate": "+10%",
        "pitch": "+0Hz"
    },
    {
        "id": "02_funny_moments",
        "title": "2. Funny Moments (Playful, cheeky, slightly sarcastic)",
        "text": "A sign outside a shop said walking cost five bucks a block. Sitting was ten. And public Wi-Fi? Twenty dollars. Basically, existing in this city was an expensive hobby.",
        "rate": "+12%",
        "pitch": "+1Hz"
    },
    {
        "id": "03_surprising_discoveries",
        "title": "3. Surprising Discoveries (Quick, expressive reactions)",
        "text": "Alex checked his smartwatch. One hundred dollars. He took a breath... ninety-nine. Another breath... ninety-eight! That's when he realized this government wasn't playing around.",
        "rate": "+14%",
        "pitch": "+2Hz"
    },
    {
        "id": "04_suspense",
        "title": "4. Suspense (Controlled tension, slightly lower energy, natural pace)",
        "text": "The stranger led him down an old flight of steps into a secret room filled with glowing monitors. He opened a database, pointed at the screen, and said: 'There is only one way to escape. Become invisible to the system.'",
        "rate": "+4%",
        "pitch": "-2Hz"
    },
    {
        "id": "05_action",
        "title": "5. Action (Faster, urgent delivery without shouting)",
        "text": "Suddenly, alarms started ringing! The terminal flashed red, security drones powered on, and the stranger grabbed Alex's jacket: 'They found us! We have to move right now!'",
        "rate": "+16%",
        "pitch": "+1Hz"
    }
]

# We will generate this suite for our top 2 recommended storyteller voices:
# Primary: en-US-AndrewNeural (modern, youthful, energetic, witty friend)
# Alternative: en-US-GuyNeural (expressive, punchy, sarcastic)
VOICES = [
    {
        "prefix": "andrew",
        "name": "Andrew (Primary Recommendation — Modern, Energetic Friend)",
        "voice": "en-US-AndrewNeural"
    },
    {
        "prefix": "guy",
        "name": "Guy (Alternative — Highly Expressive & Sarcastic)",
        "voice": "en-US-GuyNeural"
    }
]

async def render_clip(text, voice, rate, pitch, out_wav, temp_prefix="clip"):
    temp_mp3 = TEMP_DIR / f"{temp_prefix}.mp3"
    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await comm.save(str(temp_mp3))
    
    subprocess.run([
        "ffmpeg", "-y", "-i", str(temp_mp3),
        "-af", "highpass=f=75,loudnorm=I=-15.0:TP=-1.5:LRA=7.0",
        "-ar", str(SR), "-ac", "2",
        str(out_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    try:
        os.remove(temp_mp3)
    except:
        pass

async def build_suite_for_voice(v_info):
    prefix = v_info["prefix"]
    voice = v_info["voice"]
    name = v_info["name"]
    print(f"\n==========================================")
    print(f"Generating Voice Direction Suite for: {name}")
    print(f"==========================================")
    
    clip_wavs = []
    
    # 1. Render individual emotional range clips
    for m in MODES:
        out_wav = OUT_DIR / f"{prefix}_{m['id']}.wav"
        print(f"  [+] Generating {m['title']}...")
        await render_clip(
            text=m["text"],
            voice=voice,
            rate=m["rate"],
            pitch=m["pitch"],
            out_wav=out_wav,
            temp_prefix=f"{prefix}_{m['id']}"
        )
        clip_wavs.append(out_wav)
        
    # 2. Render Full Continuous Connected Showcase Story
    # Connect with natural short breathing pauses (0.18s - 0.25s)
    print(f"  [+] Assembling Full Continuous Connected Story Showcase...")
    full_audio = []
    for idx, cpath in enumerate(clip_wavs):
        sr, d = wavfile.read(cpath)
        full_audio.append(d)
        if idx < len(clip_wavs) - 1:
            pause_sec = 0.22 if idx != 2 else 0.30 # slightly longer breath before suspense
            silence = np.zeros((int(SR * pause_sec), 2), dtype=d.dtype)
            full_audio.append(silence)
            
    concat_audio = np.concatenate(full_audio)
    raw_master = TEMP_DIR / f"{prefix}_showcase_raw.wav"
    wavfile.write(raw_master, SR, concat_audio)
    
    # Master final broadcast WAV
    showcase_wav = OUT_DIR / f"{prefix}_full_story_showcase.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_master),
        "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=7.0",
        "-ar", str(SR), "-ac", "2",
        str(showcase_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    dur = len(concat_audio) / float(SR)
    print(f"  [✓] Full Showcase Story: {showcase_wav} ({dur:.2f}s)")

async def main():
    for v in VOICES:
        await build_suite_for_voice(v)
    print("\n[✓] All Voice Direction suites generated successfully in Output/doc/voice_direction/")

if __name__ == "__main__":
    asyncio.run(main())
