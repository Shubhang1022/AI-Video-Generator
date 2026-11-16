import asyncio
import os
import subprocess
from pathlib import Path
import edge_tts

OUT_DIR = Path("Output/doc/voice_direction")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Test script crafted specifically to test all 5 required emotional modes:
# 1. Normal storytelling (confident, lively, friendly)
# 2. Funny moments (playful, cheeky, slightly sarcastic)
# 3. Surprising discoveries (quick, expressive reactions)
# 4. Suspense (slightly lower energy, controlled tension, natural pace)
# 5. Action (faster, urgent delivery without shouting)

SHOWCASE_SCRIPT = """
Imagine waking up in a city where even breathing costs money.
Sounds ridiculous, right? Well, that's exactly where Alex found himself.
He was just out for a morning walk, probably thinking about breakfast, when his phone buzzed:
"NEW LAW: BREATHING COSTS ONE DOLLAR PER SECOND."
Alex laughed. He thought it was a joke.
Then he checked his smartwatch. One hundred dollars.
He took a breath... ninety-nine.
Another breath... ninety-eight.
His smile vanished.
And it only got crazier! Walking was five bucks a block. Sitting was ten. And public Wi-Fi? Twenty dollars.
Basically, existing was an expensive hobby.
So Alex ran into an alley, found a secret staircase, and met a mysterious guy in a teal parka.
The stranger opened a hidden terminal, tracked the city grid, and said:
"There's only one way out. You have to delete your identity."
Suddenly, red lights flashed across every monitor.
"UNREGISTERED ACCESS DETECTED."
Sirens started howling, drones powered up, and the stranger grabbed Alex's jacket:
"They found us! Run!"
""".strip()

# Candidate voice profiles to test
VOICE_CANDIDATES = [
    {
        "id": "andrew_energetic",
        "name": "Andrew (Moderately Fast & Energetic)",
        "voice": "en-US-AndrewNeural",
        "rate": "+12%",
        "pitch": "+0Hz",
        "description": "Natural, modern, youthful, friendly everyday guy with high conversational energy."
    },
    {
        "id": "andrew_conversational",
        "name": "Andrew (Natural Conversational)",
        "voice": "en-US-AndrewNeural",
        "rate": "+8%",
        "pitch": "+0Hz",
        "description": "Smooth, relaxed, confident friend chatting over coffee."
    },
    {
        "id": "brian_energetic",
        "name": "Brian (Brisk Storyteller)",
        "voice": "en-US-BrianNeural",
        "rate": "+10%",
        "pitch": "+0Hz",
        "description": "Crisp, clear, modern American tone with direct communicative punch."
    },
    {
        "id": "guy_expressive",
        "name": "Guy (Sarcastic & Witty)",
        "voice": "en-US-GuyNeural",
        "rate": "+8%",
        "pitch": "+0Hz",
        "description": "High emotional dynamics, cheeky inflection, natural comedic punchlines."
    },
    {
        "id": "roger_casual",
        "name": "Roger (Casual & Frank)",
        "voice": "en-US-RogerNeural",
        "rate": "+10%",
        "pitch": "+0Hz",
        "description": "Warm, laid-back, frank delivery without theatrical resonance."
    }
]

async def generate_sample(candidate):
    cid = candidate["id"]
    out_mp3 = OUT_DIR / f"{cid}.mp3"
    out_wav = OUT_DIR / f"{cid}.wav"
    
    print(f"Generating audition for: {candidate['name']} ({candidate['voice']})...")
    comm = edge_tts.Communicate(
        text=SHOWCASE_SCRIPT,
        voice=candidate["voice"],
        rate=candidate["rate"],
        pitch=candidate["pitch"]
    )
    await comm.save(str(out_mp3))
    
    # Broadcast normalize to 48kHz stereo WAV with studio mastering
    subprocess.run([
        "ffmpeg", "-y", "-i", str(out_mp3),
        "-af", "highpass=f=75,loudnorm=I=-15.0:TP=-1.5:LRA=7.0",
        "-ar", "48000", "-ac", "2",
        str(out_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Get audio duration
    ffprobe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(out_wav)
    ], text=True).strip()
    
    print(f"  [✓] {cid}.wav rendered successfully ({float(ffprobe):.2f}s)")
    return {
        "id": cid,
        "name": candidate["name"],
        "voice": candidate["voice"],
        "rate": candidate["rate"],
        "duration": round(float(ffprobe), 2),
        "path_wav": str(out_wav),
        "path_mp3": str(out_mp3)
    }

async def main():
    print("=== ZERO DOLLAR CITY: STORYTELLER VOICE AUDITION SUITE ===")
    results = []
    for c in VOICE_CANDIDATES:
        res = await generate_sample(c)
        results.append(res)
    print("\n[✓] All storyteller auditions successfully generated in Output/doc/voice_direction/")

if __name__ == "__main__":
    asyncio.run(main())

