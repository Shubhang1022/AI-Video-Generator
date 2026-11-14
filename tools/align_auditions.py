import os
import json
from faster_whisper import WhisperModel

model = WhisperModel("base", device="cpu", compute_type="int8")

auditions = [
    'cand1_guy_conversational',
    'cand2_andrew_storyteller',
    'cand3_brian_expressive',
    'cand4_christopher_engaging'
]

results = {}
for aid in auditions:
    wav_path = f"auditions/narration_rev02/{aid}.wav"
    segments, info = model.transcribe(wav_path, word_timestamps=True)
    seg_list = []
    for s in segments:
        words = [{'word': w.word, 'start': round(w.start, 2), 'end': round(w.end, 2), 'prob': round(w.probability, 2)} for w in s.words]
        seg_list.append({
            'text': s.text.strip(),
            'start': round(s.start, 2),
            'end': round(s.end, 2),
            'words': words
        })
    results[aid] = {
        'duration': round(info.duration, 2),
        'segments': seg_list
    }
    print(f"=== {aid} ===")
    for s in seg_list:
        print(f"  [{s['start']:5.2f} - {s['end']:5.2f}] {s['text']}")

with open('auditions/narration_rev02/eval_transcripts.json', 'w') as f:
    json.dump(results, f, indent=2)

