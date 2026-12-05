"""Secure backend-only credentials (.env) and Audio Studio settings management."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict

from dotenv import dotenv_values, set_key, unset_key

STUDIO_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_PATH = STUDIO_ROOT / ".env"
DEFAULT_SETTINGS_PATH = STUDIO_ROOT / "core" / "audio_studio" / "studio_settings.json"
CACHE_DIR = STUDIO_ROOT / "core" / "audio_studio" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _mask_secret(secret: str | None) -> str:
    if not secret:
        return ""
    s = secret.strip()
    if len(s) <= 8:
        return "•" * len(s)
    return f"{s[:4]}{'•' * max(6, min(18, len(s) - 8))}{s[-4:]}"


@dataclass
class AudioStudioSettings:
    # Narration Provider: "edge_tts" (free neural default), "kokoro_local" (100% offline CPU), or "elevenlabs" (strictly optional)
    provider: str = "edge_tts"

    # ElevenLabs voice parameters (never contains API key)
    elevenlabs_voice_id: str = "pNInz6obpgDQGcFmaJgB"  # Example placeholder ID; configurable manually
    elevenlabs_model_id: str = "eleven_multilingual_v2"
    speaking_speed: float = 1.0  # 0.70 .. 1.25
    stability: float = 0.40  # Lower = more expressive playful variation
    similarity_boost: float = 0.78
    style: float = 0.35
    use_speaker_boost: bool = True

    # Edge TTS permanent Roblox Brainrot Viraj-C narration preset (free neural default)
    edge_voice_id: str = "hi-IN-MadhurNeural"
    edge_pitch: str = "-3Hz"
    edge_warm_soft_eq: bool = True
    edge_pause_shaping: bool = True
    edge_normal_pause_sec: float = 0.18
    edge_reveal_pause_sec: float = 0.44
    voice_profile: str = "roblox_brainrot_storyteller"

    # Optional ElevenLabs SFX generation (strictly opt-in, quota-checked)
    elevenlabs_sfx_enabled: bool = False

    # Mix & Mastering Controls
    bgm_intensity: float = 1.0      # Multiplier (0.0 .. 2.0)
    sfx_intensity: float = 1.0      # Multiplier (0.0 .. 2.0)
    ambience_intensity: float = 1.0 # Multiplier (0.0 .. 2.0)
    narration_volume_db: float = 0.0 # Offset in dB (-6.0 .. +6.0)
    auto_ducking: bool = True
    ducking_db: float = -8.0

    # Active episode folder relative to STUDIO_ROOT
    active_project: str = "projects/slow-city-ep1"

    def to_public_dict(self) -> Dict[str, Any]:
        return asdict(self)


class AudioSettingsManager:
    """Manages backend-only API keys in `.env` and persistent non-secret audio settings."""

    def __init__(self, settings_path: Path | None = None, env_path: Path | None = None):
        self.settings_path = Path(settings_path) if settings_path else DEFAULT_SETTINGS_PATH
        self.env_path = Path(env_path) if env_path else ENV_PATH
        self.settings_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.settings_path.exists():
            self.save_settings(AudioStudioSettings())

    def get_elevenlabs_api_key(self) -> str:
        """Read API key strictly on backend from .env first, falling back to process env."""
        if self.env_path.exists():
            vals = dotenv_values(str(self.env_path))
            val = (vals.get("ELEVENLABS_API_KEY") or "").strip()
            if val:
                return val
        return (os.environ.get("ELEVENLABS_API_KEY") or "").strip()

    def set_elevenlabs_api_key(self, api_key: str) -> Dict[str, Any]:
        cleaned = (api_key or "").strip()
        if not cleaned:
            raise ValueError("API key cannot be empty.")
        if not self.env_path.exists():
            self.env_path.write_text("# Local API credentials (gitignored)\n", encoding="utf-8")
        set_key(str(self.env_path), "ELEVENLABS_API_KEY", cleaned)
        os.environ["ELEVENLABS_API_KEY"] = cleaned
        return self.get_key_status()

    def clear_elevenlabs_api_key(self) -> Dict[str, Any]:
        if self.env_path.exists():
            unset_key(str(self.env_path), "ELEVENLABS_API_KEY")
        os.environ.pop("ELEVENLABS_API_KEY", None)
        return self.get_key_status()

    def get_key_status(self) -> Dict[str, Any]:
        key = self.get_elevenlabs_api_key()
        return {
            "has_api_key": bool(key),
            "masked_key": _mask_secret(key),
            "storage": ".env (backend-only, gitignored)",
        }

    def load_settings(self) -> AudioStudioSettings:
        if not self.settings_path.exists():
            return AudioStudioSettings()
        try:
            raw = json.loads(self.settings_path.read_text(encoding="utf-8"))
        except Exception:
            return AudioStudioSettings()
        valid = {k: v for k, v in raw.items() if k in AudioStudioSettings.__dataclass_fields__}
        return AudioStudioSettings(**valid)

    def save_settings(self, settings: AudioStudioSettings) -> AudioStudioSettings:
        settings.speaking_speed = float(max(0.70, min(1.30, settings.speaking_speed)))
        settings.stability = float(max(0.0, min(1.0, settings.stability)))
        settings.similarity_boost = float(max(0.0, min(1.0, settings.similarity_boost)))
        settings.style = float(max(0.0, min(1.0, settings.style)))
        settings.bgm_intensity = float(max(0.0, min(2.0, settings.bgm_intensity)))
        settings.sfx_intensity = float(max(0.0, min(2.0, settings.sfx_intensity)))
        settings.ambience_intensity = float(max(0.0, min(2.0, settings.ambience_intensity)))
        settings.narration_volume_db = float(max(-9.0, min(9.0, settings.narration_volume_db)))
        settings.ducking_db = float(max(-16.0, min(0.0, settings.ducking_db)))
        if settings.provider not in ("edge_tts", "kokoro_local", "elevenlabs"):
            settings.provider = "edge_tts"

        self.settings_path.write_text(
            json.dumps(settings.to_public_dict(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return settings

    def update_settings(self, patch: Dict[str, Any]) -> AudioStudioSettings:
        curr = self.load_settings()
        data = curr.to_public_dict()
        for k, v in patch.items():
            # Never store API keys in settings JSON!
            if "api_key" in k.lower() or "secret" in k.lower():
                continue
            if k in data and v is not None:
                data[k] = v
        return self.save_settings(AudioStudioSettings(**data))

    def get_public_payload(self) -> Dict[str, Any]:
        return {
            "settings": self.load_settings().to_public_dict(),
            "credentials": self.get_key_status(),
        }

