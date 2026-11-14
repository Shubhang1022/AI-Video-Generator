import asyncio
import os
import subprocess
import edge_tts
from scipy.io import wavfile
import numpy as np

os.makedirs('auditions/narration_rev02', exist_ok=True)

# Conversational script with natural pauses and storytelling rhythm
script_plain = "Imagine waking up in a city where even breathing costs money! Well, that's what happened to Alex. The second he checked his watch... ten dollars vanished! So he did what any genius would do: he stopped breathing! Until the guards spotted him!"

candidates = [
    {
        'id': 'cand1_guy_conversational',
        'voice': 'en-US-GuyNeural',
        'rate': '+4%',
        'pitch': '+1Hz',
        'desc': 'Guy Neural - Conversational, punchy, slightly upbeat'
    },
    {
        'id': 'cand2_andrew_storyteller',
        'voice': 'en-US-AndrewNeural',
        'rate': '+3%',
        'pitch': '+0Hz',
        'desc': 'Andrew Neural - Warm, casual friend telling an unbelievable story'
    },
    {
        'id': 'cand3_brian_expressive',
        'voice': 'en-US-BrianNeural',
        'rate': '+2%',
        'pitch': '+0Hz',
        'desc': 'Brian Neural - Rich, dynamic, comedic storytelling inflection'
    },
    {
        'id': 'cand4_christopher_engaging',
        'voice': 'en-US-ChristopherNeural',
        'rate': '+3%',
        'pitch': '+0Hz',
        'desc': 'Christopher Neural - Narrative cadence with dramatic comedic pauses'
    }
]

async def run_audition():
    results = []
    for c in candidates:
        mp3_out = f"auditions/narration_rev02/{c['id']}.mp3"
        wav_out = f"auditions/narration_rev02/{c['id']}.wav"
        comm = edge_tts.Communicate(script_plain, c['voice'], rate=c['rate'], pitch=c['pitch'])
        await comm.save(mp3_out)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3_out, '-ar', '48000', '-ac', '1', wav_out], check=True)
        
        sr, data = wavfile.read(wav_out)
        dur = len(data) / sr
        data_f = data.astype(np.float32) / 32768.0
        rms = np.sqrt(np.mean(data_f**2))
        rms_db = 20 * np.log10(rms + 1e-6)
        
        results.append({
            'id': c['id'],
            'voice': c['voice'],
            'desc': c['desc'],
            'dur': dur,
            'rms_db': rms_db,
            'wav': wav_out
        })
        print(f"[{c['id']}] Voice: {c['voice']} | Duration: {dur:.2f}s | RMS: {rms_db:.2f} dBFS")

    return results

if __name__ == '__main__':
    asyncio.run(run_audition())

