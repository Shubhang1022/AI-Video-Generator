"""Natural Hinglish voice direction, pronunciation normalization, and 6-scene segmentation."""

from __future__ import annotations

import re
from typing import Any, Dict, List

# Pronunciation rules preserving Hindi+English code-switching rhythm
# without altering story meaning or comedic timing.
PRONUNCIATION_MAP_HINGLISH = {
    r"\b2\s*km/h\b": "two kilometer per hour",
    r"\b2\s*KM/H\b": "two kilometer per hour",
    r"\b40\+\b": "forty plus",
    r"\b40\b": "forty",
    r"\b44\b": "forty-four",
    r"\b14\b": "fourteen",
    r"₹\s*2,?000": "do hazaar rupay",
    r"\b2,?000\b": "do hazaar",
    r"\b5\s*min\b": "paanch minute",
    r"\bPOV\b": "P O V",
    r"\bchallan\b": "chalaan",
    r"\bChallan\b": "Chalaan",
}

PRONUNCIATION_MAP_DEVANAGARI_HINT = {
    r"\b2\s*km/h\b": "two kilometer per hour",
    r"\b2\s*KM/H\b": "two kilometer per hour",
    r"₹\s*2,?000": "दो हज़ार",
    r"\b2,?000\b": "दो हज़ार",
    r"\b40\b": "forty",
    r"\b5\b": "पाँच",
    r"\bslow-motion\b": "slow-motion",
}


def normalize_for_elevenlabs(text: str) -> str:
    """Normalize Hinglish script for natural Indian creator delivery on ElevenLabs Multilingual v2."""
    out = text.strip()
    for pat, repl in PRONUNCIATION_MAP_HINGLISH.items():
        out = re.sub(pat, repl, out)
    # Preserve natural dramatic pauses cleanly
    out = out.replace("—", "... ").replace("  ", " ")
    return out.strip()


def normalize_for_edge_tts(tts_text: str) -> str:
    """
    Normalize hybrid Devanagari/English script for Indian Neural Edge TTS (Viraj-C refined).
    Strips awkward mid-clause commas/em-dashes that create choppy hitches while preserving
    authentic natural flow and explicit reveal cues cleanly.
    """
    out = tts_text.strip()
    for pat, repl in PRONUNCIATION_MAP_DEVANAGARI_HINT.items():
        out = re.sub(pat, repl, out)
    # Remove artificial comma hitches before English noun phrases while keeping natural clause rhythm
    out = out.replace("—", " ").replace("...", "...")
    out = re.sub(r"\s{2,}", " ", out)
    return out.strip()


def get_voice_direction_for_scene(scene_num: int) -> Dict[str, Any]:
    """
    Permanent Roblox Brainrot Viraj-C scene-level voice direction:
    Maintains warm -3Hz chest resonance baseline, moderately energetic +8..+11% pace,
    and subtle -1Hz/+11% expressive emphasis ONLY on funny/surprising turns.
    """
    directions = {
        1: {
            "beat": "Hook",
            "energy": "playful_curious",
            "rate": "+8%",
            "pitch": "-3Hz",
            "rate_delta": 0.04,
            "stability": 0.44,
            "style": 0.30,
            "notes": "Warm relaxed hook (-3Hz); clean setup flow without rushing.",
        },
        2: {
            "beat": "City Rules",
            "energy": "light_investigative",
            "rate": "+9%",
            "pitch": "-3Hz",
            "rate_delta": 0.06,
            "stability": 0.45,
            "style": 0.28,
            "notes": "Conversational observation clarifying 'two kilometer per hour' cleanly.",
        },
        3: {
            "beat": "Speed Camera",
            "energy": "sudden_shock_comedy",
            "rate": "+11%",
            "pitch": "-1Hz",
            "rate_delta": 0.06,
            "stability": 0.36,
            "style": 0.42,
            "notes": "Funny/surprising emphasis (-1Hz lift on FLASH! & challan) without shouting.",
        },
        4: {
            "beat": "Football Accident",
            "energy": "rising_surprise",
            "rate": "+9%",
            "pitch": "-2Hz",
            "rate_delta": 0.04,
            "stability": 0.38,
            "style": 0.38,
            "notes": "0.44s reveal pause before trip/slip climax, smooth continuous landing.",
        },
        5: {
            "beat": "Skateboard Chase",
            "energy": "fast_excited",
            "rate": "+11%",
            "pitch": "-2Hz",
            "rate_delta": 0.08,
            "stability": 0.34,
            "style": 0.48,
            "notes": "Moderately energetic chase storytelling while preserving Hindi/English clarity.",
        },
        6: {
            "beat": "Final Punchline",
            "energy": "chaotic_climax_payoff",
            "rate": "+10%",
            "pitch": "-3Hz",
            "rate_delta": 0.10,
            "stability": 0.32,
            "style": 0.52,
            "notes": "Warm amused chase build, 0.44s reveal pause before speed breaker & grounded punchline fall.",
        },
    }
    return directions.get(scene_num, directions[1])


def prepare_hinglish_segments(scenes_raw: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Validate and enrich scene script objects with normalized Hinglish text,
    Edge-TTS hybrid Devanagari text, voice direction metadata, and character estimates.
    """
    prepared: List[Dict[str, Any]] = []
    for item in scenes_raw:
        sc = int(item["scene"])
        roman = item.get("roman_text", "").strip()
        tts_hi = item.get("tts_text", roman).strip()
        el_text = normalize_for_elevenlabs(item.get("elevenlabs_text") or roman)
        edge_text = normalize_for_edge_tts(tts_hi)
        direction = get_voice_direction_for_scene(sc)
        raw_passages = item.get("passages") or []
        norm_passages = []
        for p in raw_passages:
            norm_passages.append({
                "tts_text": p.get("tts_text", "").strip(),
                "edge_normalized_text": normalize_for_edge_tts(p.get("tts_text", "")),
                "rate": p.get("rate") or direction.get("rate", "+9%"),
                "pitch": p.get("pitch") or direction.get("pitch", "-3Hz"),
                "pause_after": float(p.get("pause_after", 0.0)),
            })
        prepared.append({
            "scene": sc,
            "slot_start": float(item["slot_start"]),
            "slot_max_end": float(item["slot_max_end"]),
            "roman_text": roman,
            "tts_text": tts_hi,
            "edge_normalized_text": edge_text,
            "elevenlabs_normalized_text": el_text,
            "char_count_elevenlabs": len(el_text),
            "direction": direction,
            "rate": item.get("viraj_rate") or direction.get("rate", "+9%"),
            "pitch": item.get("pitch") or direction.get("pitch", "-3Hz"),
            "passages": norm_passages,
        })
    return prepared

