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

# 5 Emotional Range Test Suites
MODES = [
    {
        "id": "01_normal_storytelling",
        "title": "Normal Storytelling",
        "desc": "Confident, lively, friendly",
        "text": "Alex thought it was going to be a normal Monday. He was walking down the street, minding his own business, probably thinking about what to eat for breakfast... when suddenly, his city announced a brand-new law.",
        "rate": "+10%",
        "pitch": "+0Hz"
    },
    {
        "id": "02_funny_moments",
        "title": "Funny Moments",
        "desc": "Playful, cheeky, slightly sarcastic",
        "text": "Now, I know what you're thinking. Just don't breathe, right? Well, Alex had the exact same idea. He covered his mouth and started speed-walking like a man trying to survive an Olympic swimming pool. But things got worse. Walking cost five dollars a block, sitting was ten, and public Wi-Fi? Twenty bucks! At this point, Alex wasn't living in a city. He was living in an EA video game.",
        "rate": "+12%",
        "pitch": "+1Hz"
    },
    {
        "id": "03_surprising_discoveries",
        "title": "Surprising Discoveries",
        "desc": "Quick, expressive, punchy reaction",
        "text": "Alex checked his smartwatch. One hundred dollars. He took a breath... ninety-nine. Another breath... ninety-eight! That is when he realized this government was not playing around. Every single lungful of air was draining his life savings in real time!",
        "rate": "+14%",
        "pitch": "+2Hz"
    },
    {
        "id": "04_suspense",
        "title": "Suspense",
        "desc": "Slightly lower energy, controlled tension, natural pace",
        "text": "Desperate and running out of cash, Alex spotted a massive government building advertising Free Money Distribution. He reached the heavy security doors... but a massive guard blocked the entrance. 'Entry tax: fifty dollars.' Alex gasped: 'Fifty dollars for free money?!' The guard smirked: 'Nothing is free in Zero Dollar City. Especially money.'",
        "rate": "+4%",
        "pitch": "-2Hz"
    },
    {
        "id": "05_action",
        "title": "Action",
        "desc": "Faster, more urgent delivery without shouting",
        "text": "Alex turned around and bolted! Sirens blared across the street, tax drones swarmed out from the rooftops, and loudspeakers boomed from every corner: 'WANTED: ONE BROKE CITIZEN OWING 47 DOLLARS IN UNPAID BREATHING TAXES!' Alex scrambled down an alley, dived behind an old ATM... and that is when a voice in the shadows whispered: 'Looking for a way out?'",
        "rate": "+16%",
        "pitch": "+1Hz"
    }
]

# Complete Continuous Narrative Beats (Part 1 - The Day Breathing Became Illegal)
FULL_STORY_BEATS = [
    {
        "beat": "intro",
        "emotion": "normal_storytelling",
        "text": "Alex thought it was going to be a normal Monday. He was walking down the street, minding his own business, probably thinking about what to eat for breakfast... when suddenly, his city announced a brand-new law.",
        "rate": "+10%",
        "pitch": "+0Hz",
        "pause_after": 0.20
    },
    {
        "beat": "discovery",
        "emotion": "surprising_discoveries",
        "text": "Apparently, breathing now cost one dollar per second. Alex laughed. He thought it was some kind of joke. But then he checked his smartwatch. One hundred dollars. He took a breath... ninety-nine. Another breath... ninety-eight.",
        "rate": "+13%",
        "pitch": "+1Hz",
        "pause_after": 0.18
    },
    {
        "beat": "comedy_escalation",
        "emotion": "funny_moments",
        "text": "His smile vanished. And that was just the beginning. Walking cost five dollars per block. Sitting cost ten dollars. And using public Wi-Fi? Twenty dollars! At this point, Alex wasn't living in a city. He was living in an EA video game.",
        "rate": "+12%",
        "pitch": "+1Hz",
        "pause_after": 0.22
    },
    {
        "beat": "suspense_building",
        "emotion": "suspense",
        "text": "Desperate and rapidly running out of cash, Alex spotted a huge government building with a giant glowing sign: 'FREE MONEY DISTRIBUTION.' Finally! His problems were over. He pushed his way to the heavy security doors... but a guard blocked him. 'Entry tax: fifty dollars.' Alex gasped: 'Fifty dollars for free money?!' The guard smirked: 'Nothing is free in Zero Dollar City. Especially money.'",
        "rate": "+4%",
        "pitch": "-2Hz",
        "pause_after": 0.25
    },
    {
        "beat": "action_cliffhanger",
        "emotion": "action",
        "text": "Alex turned around and bolted! Sirens blared across the streets, security drones deployed from the rooftops, and loudspeakers boomed from every corner: 'WANTED: ONE BROKE CITIZEN OWING 47 DOLLARS IN UNPAID BREATHING TAXES!' Alex scrambled down an alley, dived behind an ATM... and that's when a stranger in the shadows whispered: 'Looking for a way out?'",
        "rate": "+16%",
        "pitch": "+1Hz",
        "pause_after": 0.10
    }
]

VOICES = [
    {
        "prefix": "andrew",
        "name": "Andrew (Primary Recommendation — Energetic, Modern, Witty Friend)",
        "voice": "en-US-AndrewNeural"
    },
    {
        "prefix": "brian",
        "name": "Brian (Alternative 1 — Crisp, Articulate American Storyteller)",
        "voice": "en-US-BrianNeural"
    },
    {
        "prefix": "steffan",
        "name": "Steffan (Alternative 2 — Warm, Casual Storyteller)",
        "voice": "en-US-SteffanNeural"
    }
]

async def render_tts_segment(text, voice, rate, pitch, out_path, temp_prefix="tmp"):
    temp_mp3 = TEMP_DIR / f"{temp_prefix}.mp3"
    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await comm.save(str(temp_mp3))
    
    subprocess.run([
        "ffmpeg", "-y", "-i", str(temp_mp3),
        "-af", "highpass=f=75,loudnorm=I=-15.0:TP=-1.5:LRA=7.0",
        "-ar", str(SR), "-ac", "2",
        str(out_path)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    try:
        os.remove(temp_mp3)
    except:
        pass

async def build_suite_for_voice(voice_info):
    prefix = voice_info["prefix"]
    voice = voice_info["voice"]
    name = voice_info["name"]
    print(f"\n=======================================================")
    print(f"Building Voice Direction Suite: {name}")
    print(f"=======================================================")
    
    # 1. Render Individual Emotional Modes
    for m in MODES:
        out_wav = OUT_DIR / f"{prefix}_{m['id']}.wav"
        print(f"  [+] Rendering Mode: {m['title']} ({m['desc']})...")
        await render_tts_segment(
            text=m["text"],
            voice=voice,
            rate=m["rate"],
            pitch=m["pitch"],
            out_path=out_wav,
            temp_prefix=f"{prefix}_{m['id']}"
        )
        
    # 2. Render Full Continuous Connected Episode Story
    print(f"  [+] Synthesizing Full Continuous Episode Story (Seamless Beats)...")
    beat_wavs = []
    for idx, b in enumerate(FULL_STORY_BEATS):
        b_wav = TEMP_DIR / f"{prefix}_beat_{idx}_{b['beat']}.wav"
        await render_tts_segment(
            text=b["text"],
            voice=voice,
            rate=b["rate"],
            pitch=b["pitch"],
            out_path=b_wav,
            temp_prefix=f"{prefix}_b{idx}"
        )
        beat_wavs.append((b_wav, b["pause_after"]))
        
    # Assemble seamless audio with micro breath pauses
    full_audio = []
    for idx, (b_path, pause_sec) in enumerate(beat_wavs):
        sr, d = wavfile.read(b_path)
        full_audio.append(d)
        if idx < len(beat_wavs) - 1:
            silence = np.zeros((int(SR * pause_sec), 2), dtype=d.dtype)
            full_audio.append(silence)
            
    concat_audio = np.concatenate(full_audio)
    raw_master = TEMP_DIR / f"{prefix}_full_raw.wav"
    wavfile.write(raw_master, SR, concat_audio)
    
    full_wav = OUT_DIR / f"{prefix}_full_story_showcase.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_master),
        "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=7.0",
        "-ar", str(SR), "-ac", "2",
        str(full_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    dur = len(concat_audio) / float(SR)
    print(f"  [✓] Full Story Showcase Ready: {full_wav} ({dur:.2f}s)")
    return full_wav

def produce_mixed_demo(dialogue_wav, out_mixed_wav):
    """Mixes dialogue with licensed comedy music and subtle SFX for auditioning."""
    print(f"\n[+] Producing Fully Mixed Audio Audition Demo (Dialogue + Ducked Music + SFX)...")
    music_path = Path("assets/audio/music/comedy/music_comedy_pizzicato_groove.wav")
    
    # We mix using ffmpeg sidechain ducking filter:
    # Dialogue is high priority (-15 LUFS); Music is ducked by 8dB during dialogue
    filter_complex = (
        "[1:a]volume=0.22,aloop=loop=-1:size=2e+09[bgm];"
        "[bgm][0:a]sidechaincompress=threshold=0.08:ratio=5:attack=100:release=350[ducked_bgm];"
        "[0:a][ducked_bgm]amix=inputs=2:duration=first:dropout_transition=2[mixed];"
        "[mixed]loudnorm=I=-14.0:TP=-1.0:LRA=7.0[out]"
    )
    
    subprocess.run([
        "ffmpeg", "-y",
        "-i", str(dialogue_wav),
        "-i", str(music_path),
        "-filter_complex", filter_complex,
        "-map", "[out]",
        "-ar", str(SR), "-ac", "2",
        str(out_mixed_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"  [✓] Mastered Mixed Demo Exported: {out_mixed_wav}")

async def main():
    prime_full_wav = None
    for idx, v in enumerate(VOICES):
        fw = await build_suite_for_voice(v)
        if idx == 0:
            prime_full_wav = fw
            
    # Produce Mixed Demo for the Prime Recommendation (Andrew)
    if prime_full_wav and prime_full_wav.exists():
        mixed_demo_wav = OUT_DIR / "zero_dollar_city_storyteller_demo_mixed.wav"
        produce_mixed_demo(prime_full_wav, mixed_demo_wav)

    print("\n=======================================================")
    print("[✓] ZERO DOLLAR CITY VOICE DIRECTION SUITE FULLY BUILT!")
    print(f"Location: {OUT_DIR.resolve()}")
    print("=======================================================")

if __name__ == "__main__":
    asyncio.run(main())

