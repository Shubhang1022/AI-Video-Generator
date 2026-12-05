"""Audio & Voice Production Studio package for AI Video Studio / Roblox Brainrot v2.0."""

from .config import AudioSettingsManager, STUDIO_ROOT
from .hinglish import prepare_hinglish_segments, normalize_for_elevenlabs, normalize_for_edge_tts
from .tts_providers import (
    QuotaExceededError,
    ProviderUnavailableError,
    EdgeTTSProvider,
    ElevenLabsProvider,
    ElevenLabsSFXProvider,
    get_provider,
)

__all__ = [
    "AudioSettingsManager",
    "STUDIO_ROOT",
    "prepare_hinglish_segments",
    "normalize_for_elevenlabs",
    "normalize_for_edge_tts",
    "QuotaExceededError",
    "ProviderUnavailableError",
    "EdgeTTSProvider",
    "ElevenLabsProvider",
    "ElevenLabsSFXProvider",
    "get_provider",
]

