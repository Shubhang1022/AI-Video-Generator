"""TTS and optional SFX provider abstraction supporting ElevenLabs API and local Edge TTS fallback."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import shutil
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional

import edge_tts
import httpx
import numpy as np
from scipy.io import wavfile

from .config import AudioSettingsManager, AudioStudioSettings, CACHE_DIR

SR = 48000
ELEVENLABS_BASE = "https://api.elevenlabs.io/v1"


class QuotaExceededError(RuntimeError):
    """Raised when uncached generation would exceed account character quota."""


class ProviderUnavailableError(RuntimeError):
    """Raised when a configured remote provider cannot be reached or lacks credentials."""


def _sha256_key(payload: Dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()[:24]


WARM_SOFT_EQ_FILTER = (
    "highpass=f=75,"
    "equalizer=f=180:t=q:w=1.2:g=1.6,"
    "equalizer=f=450:t=q:w=1.3:g=-1.6,"
    "equalizer=f=3200:t=q:w=1.2:g=1.4,"
    "loudnorm=I=-15.0:TP=-1.0:LRA=7.0"
)


def _normalize_to_wav(
    raw_audio_path: Path,
    norm_wav_path: Path,
    warm_soft_eq: bool = False,
    pause_shaping: bool = False,
    normal_pause_sec: float = 0.18,
    reveal_pause_sec: float = 0.44,
    reveal_pause_count: int = 1,
) -> float:
    """Clean 75Hz highpass (+ optional Viraj-C Warm-Soft EQ & selective pause shaping), -15.0 LUFS, 48kHz stereo."""
    norm_wav_path.parent.mkdir(parents=True, exist_ok=True)
    af_chain = WARM_SOFT_EQ_FILTER if warm_soft_eq else "highpass=f=75,loudnorm=I=-15.0:TP=-1.5:LRA=7.0"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(raw_audio_path),
            "-af", af_chain,
            "-ar", str(SR), "-ac", "2",
            str(norm_wav_path),
        ],
        check=True,
    )
    sr, data = wavfile.read(str(norm_wav_path))
    fl = data.astype(np.float32) / 32768.0
    mono = np.abs(fl) if fl.ndim == 1 else np.max(np.abs(fl), axis=1)

    if pause_shaping:
        win = int(0.02 * sr)
        abs_mono = np.mean(np.abs(fl), axis=1) if fl.ndim == 2 else np.abs(fl)
        silent = np.array([np.mean(abs_mono[i : i + win]) < 0.008 for i in range(0, len(abs_mono), win)])
        runs = []
        i = 0
        while i < len(silent):
            j = i
            while j < len(silent) and silent[j] == silent[i]:
                j += 1
            runs.append((silent[i], i, j))
            i = j
        internal_sil = [idx for idx, (is_s, s, e) in enumerate(runs) if is_s and s > 0 and e < len(silent) and (e - s) >= 8]
        reveal_set = set(internal_sil[-reveal_pause_count:]) if (reveal_pause_count > 0 and len(internal_sil) >= reveal_pause_count) else set()
        chunks = []
        for idx, (is_s, s, e) in enumerate(runs):
            if not is_s:
                chunks.append(fl[s * win : min(len(fl), e * win)])
            elif s > 0 and e < len(silent):
                cap = reveal_pause_sec if idx in reveal_set else normal_pause_sec
                take_sec = min((e - s) * 0.02, cap)
                take_frames = max(1, int(round(take_sec / 0.02)))
                seg = fl[s * win : min(len(fl), (s + take_frames) * win)].copy()
                fade = min(int(0.01 * sr), len(seg) // 2)
                if fade > 0:
                    seg[-fade:] *= np.linspace(1.0, 0.25, fade)[:, None] if seg.ndim == 2 else np.linspace(1.0, 0.25, fade)
                chunks.append(seg)
        if chunks:
            fl = np.concatenate(chunks, axis=0)

    mono_trim = np.abs(fl) if fl.ndim == 1 else np.max(np.abs(fl), axis=1)
    idx = np.where(mono_trim > 0.012)[0]
    if len(idx):
        s = max(0, idx[0] - int(0.03 * sr))
        e = min(len(fl), idx[-1] + int(0.05 * sr))
        fl = fl[s:e]
        fade = min(int(0.015 * sr), len(fl) // 4)
        if fade > 0:
            ramp_in = np.linspace(0, 1, fade)
            ramp_out = np.linspace(1, 0, fade)
            fl[:fade] *= ramp_in[:, None] if fl.ndim == 2 else ramp_in
            fl[-fade:] *= ramp_out[:, None] if fl.ndim == 2 else ramp_out
    wavfile.write(str(norm_wav_path), sr, (np.clip(fl, -0.99, 0.99) * 32767.0).astype(np.int16))
    return round(len(fl) / float(sr), 3)


def _ffprobe_duration(wav_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(wav_path),
        ],
        text=True,
    ).strip()
    return round(float(out), 3)


class TTSProvider(ABC):
    provider_id: str = "base"

    @abstractmethod
    def test_connection(self) -> Dict[str, Any]:
        ...

    @abstractmethod
    def list_voices(self) -> Dict[str, Any]:
        ...

    @abstractmethod
    def estimate_quota(
        self,
        segments: List[Dict[str, Any]],
        settings: AudioStudioSettings,
        cache_dir: Optional[Path] = None,
        force_regen: bool = False,
    ) -> Dict[str, Any]:
        ...

    @abstractmethod
    def synthesize_segment(
        self,
        scene_id: int,
        segment: Dict[str, Any],
        output_wav: Path,
        settings: AudioStudioSettings,
        cache_dir: Optional[Path] = None,
        force_regen: bool = False,
    ) -> Dict[str, Any]:
        ...

    @abstractmethod
    def audition(
        self,
        text: str,
        output_wav: Path,
        settings: AudioStudioSettings,
        cache_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        ...


class EdgeTTSProvider(TTSProvider):
    """Free neural local/cloud fallback using Edge TTS (zero ElevenLabs quota consumption)."""

    provider_id = "edge_tts"

    def __init__(self, cache_root: Optional[Path] = None):
        self.cache_root = cache_root or (CACHE_DIR / "edge_tts")
        self.cache_root.mkdir(parents=True, exist_ok=True)

    def test_connection(self) -> Dict[str, Any]:
        return {
            "ok": True,
            "provider": "edge_tts",
            "tier": "free_fallback",
            "status": "ready",
            "message": "Local Edge Neural TTS fallback ready (0 paid quota used).",
            "quota": {
                "unlimited_local_fallback": True,
                "remaining_characters": None,
                "character_limit": None,
            },
            "capabilities": {
                "tts": True,
                "voice_audition": True,
                "custom_voices": True,
                "sfx_generation": False,
            },
        }

    def list_voices(self) -> Dict[str, Any]:
        voices = [
            {
                "voice_id": "hi-IN-MadhurNeural",
                "name": "Madhur Neural (Indian Hindi/Hinglish Male)",
                "category": "builtin_hinglish",
                "preview_url": None,
            },
            {
                "voice_id": "hi-IN-SwaraNeural",
                "name": "Swara Neural (Indian Hindi/Hinglish Female)",
                "category": "builtin_hinglish",
                "preview_url": None,
            },
            {
                "voice_id": "en-IN-PrabhatNeural",
                "name": "Prabhat Neural (Indian English Male)",
                "category": "builtin_indian_english",
                "preview_url": None,
            },
            {
                "voice_id": "en-IN-NeerjaNeural",
                "name": "Neerja Neural (Indian English Female)",
                "category": "builtin_indian_english",
                "preview_url": None,
            },
        ]
        return {"ok": True, "provider": "edge_tts", "voices": voices}

    def _compute_rate_str(self, segment: Dict[str, Any], settings: AudioStudioSettings) -> str:
        base_rate_str = segment.get("rate") or (segment.get("direction") or {}).get("rate") or "+9%"
        try:
            base_pct = int(str(base_rate_str).replace("%", "").replace("+", ""))
        except Exception:
            base_pct = 9
        # Apply user speaking_speed slider offset around 1.0
        slider_pct = int(round((settings.speaking_speed - 1.0) * 100.0))
        total_pct = max(-30, min(45, base_pct + slider_pct))
        return f"+{total_pct}%" if total_pct >= 0 else f"{total_pct}%"

    def _compute_pitch_str(self, segment: Dict[str, Any], settings: AudioStudioSettings) -> str:
        seg_pitch = segment.get("pitch") or (segment.get("direction") or {}).get("pitch")
        if seg_pitch:
            return str(seg_pitch)
        return getattr(settings, "edge_pitch", "-3Hz") or "-3Hz"

    def _cache_key(self, text: str, voice_id: str, rate_str: str, pitch_str: str = "-3Hz", settings: Optional[AudioStudioSettings] = None) -> str:
        return _sha256_key({
            "provider": "edge_tts",
            "voice_id": voice_id,
            "rate": rate_str,
            "pitch": pitch_str,
            "warm_eq": bool(getattr(settings, "edge_warm_soft_eq", True)) if settings else False,
            "pause_shaping": bool(getattr(settings, "edge_pause_shaping", True)) if settings else False,
            "norm_p": float(getattr(settings, "edge_normal_pause_sec", 0.18)) if settings else 0.18,
            "rev_p": float(getattr(settings, "edge_reveal_pause_sec", 0.44)) if settings else 0.44,
            "text": text,
        })

    def estimate_quota(
        self,
        segments: List[Dict[str, Any]],
        settings: AudioStudioSettings,
        cache_dir: Optional[Path] = None,
        force_regen: bool = False,
    ) -> Dict[str, Any]:
        cdir = cache_dir or self.cache_root
        voice_id = settings.edge_voice_id or "hi-IN-MadhurNeural"
        items = []
        total_chars = 0
        for seg in segments:
            text = seg.get("edge_normalized_text") or seg.get("tts_text") or seg.get("roman_text", "")
            rate_str = self._compute_rate_str(seg, settings)
            pitch_str = self._compute_pitch_str(seg, settings)
            key = self._cache_key(text, voice_id, rate_str, pitch_str, settings)
            cached = (cdir / f"{key}.wav").exists() and not force_regen
            chars = len(text)
            total_chars += chars
            items.append({
                "scene": seg["scene"],
                "characters": chars,
                "cached": cached,
                "uncached_characters": 0,
            })
        return {
            "provider": "edge_tts",
            "total_characters": total_chars,
            "uncached_characters": 0,
            "estimated_cost_characters": 0,
            "within_quota": True,
            "remaining_characters": None,
            "tier": "free_fallback",
            "scenes": items,
        }

    async def _run_edge(self, text: str, voice_id: str, rate_str: str, pitch_str: str, out_mp3: Path):
        for attempt in range(4):
            try:
                comm = edge_tts.Communicate(text, voice_id, rate=rate_str, pitch=pitch_str)
                await comm.save(str(out_mp3))
                return
            except Exception:
                if attempt == 3:
                    raise
                await asyncio.sleep(0.8)

    def synthesize_segment(
        self,
        scene_id: int,
        segment: Dict[str, Any],
        output_wav: Path,
        settings: AudioStudioSettings,
        cache_dir: Optional[Path] = None,
        force_regen: bool = False,
    ) -> Dict[str, Any]:
        cdir = cache_dir or self.cache_root
        cdir.mkdir(parents=True, exist_ok=True)
        voice_id = settings.edge_voice_id or "hi-IN-MadhurNeural"
        text = segment.get("edge_normalized_text") or segment.get("tts_text") or segment.get("roman_text", "")
        rate_str = self._compute_rate_str(segment, settings)
        pitch_str = self._compute_pitch_str(segment, settings)
        key = self._cache_key(text, voice_id, rate_str, pitch_str, settings)
        cached_wav = cdir / f"{key}.wav"

        output_wav.parent.mkdir(parents=True, exist_ok=True)
        if cached_wav.exists() and not force_regen:
            shutil.copy2(cached_wav, output_wav)
            dur = _ffprobe_duration(output_wav)
            return {
                "scene": scene_id,
                "provider": "edge_tts",
                "voice_id": voice_id,
                "wav": str(output_wav),
                "duration": dur,
                "cached": True,
                "chars_spent": 0,
                "cache_key": key,
            }

        tmp_mp3 = output_wav.with_name(f"edge_tmp_{key}.mp3")
        asyncio.run(self._run_edge(text, voice_id, rate_str, pitch_str, tmp_mp3))
        dur = _normalize_to_wav(
            tmp_mp3,
            cached_wav,
            warm_soft_eq=bool(getattr(settings, "edge_warm_soft_eq", True)),
            pause_shaping=bool(getattr(settings, "edge_pause_shaping", True)),
            normal_pause_sec=float(getattr(settings, "edge_normal_pause_sec", 0.18)),
            reveal_pause_sec=float(getattr(settings, "edge_reveal_pause_sec", 0.44)),
        )
        if tmp_mp3.exists():
            tmp_mp3.unlink()
        shutil.copy2(cached_wav, output_wav)
        return {
            "scene": scene_id,
            "provider": "edge_tts",
            "voice_id": voice_id,
            "wav": str(output_wav),
            "duration": dur,
            "cached": False,
            "chars_spent": 0,
            "cache_key": key,
        }

    def audition(
        self,
        text: str,
        output_wav: Path,
        settings: AudioStudioSettings,
        cache_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        seg = {
            "scene": 0,
            "edge_normalized_text": text,
            "rate": "+9%",
            "pitch": getattr(settings, "edge_pitch", "-3Hz"),
        }
        return self.synthesize_segment(0, seg, output_wav, settings, cache_dir=cache_dir, force_regen=False)


class ElevenLabsProvider(TTSProvider):
    """
    Quota-safe ElevenLabs TTS API Provider.
    Reads ELEVENLABS_API_KEY exclusively from backend `.env`.
    Enforces free-tier character limits & deduplicates all requests via SHA256 cache.
    """

    provider_id = "elevenlabs"

    def __init__(self, settings_mgr: AudioSettingsManager, cache_root: Optional[Path] = None, timeout: float = 25.0):
        self.settings_mgr = settings_mgr
        self.cache_root = cache_root or (CACHE_DIR / "elevenlabs_tts")
        self.cache_root.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout

    def _headers(self) -> Dict[str, str]:
        api_key = self.settings_mgr.get_elevenlabs_api_key()
        if not api_key:
            raise ProviderUnavailableError(
                "ElevenLabs API key not configured. Enter your key in Audio & Voice Settings (.env) or switch to Local Edge TTS."
            )
        return {"xi-api-key": api_key, "Accept": "application/json"}

    def _parse_api_error(self, resp: httpx.Response) -> str:
        try:
            data = resp.json()
            detail = data.get("detail", data)
            if isinstance(detail, dict):
                msg = detail.get("message") or detail.get("status") or str(detail)
            else:
                msg = str(detail)
        except Exception:
            msg = resp.text[:300]
        if resp.status_code == 401:
            return f"Authentication failed (401): Check your ElevenLabs API key. Detail: {msg}"
        if resp.status_code == 403:
            return f"Permission or account restriction (403): Feature disabled on current tier or key scope. Detail: {msg}"
        if resp.status_code == 402:
            if "library voices" in msg.lower():
                return (
                    "Free-tier voice restriction (402): This Voice ID is a Community Library voice, which ElevenLabs "
                    "blocks on Free Tier API calls. Switch to a built-in Premade Voice ID (or upgrade plan), or use Local Edge TTS. "
                    f"Detail: {msg}"
                )
            return f"Paid plan / quota restriction (402): Free-tier limit reached; paid upgrade blocked intentionally. Detail: {msg}"
        if resp.status_code == 429:
            return f"Rate or concurrency limit exceeded (429): Please wait before retrying. Detail: {msg}"
        return f"ElevenLabs API error ({resp.status_code}): {msg}"

    def test_connection(self) -> Dict[str, Any]:
        try:
            headers = self._headers()
        except ProviderUnavailableError as e:
            return {
                "ok": False,
                "provider": "elevenlabs",
                "status": "missing_key",
                "message": str(e),
                "quota": None,
                "capabilities": {"tts": False, "voice_audition": False, "sfx_generation": False},
            }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                sub_resp = client.get(f"{ELEVENLABS_BASE}/user/subscription", headers=headers)
                if sub_resp.status_code >= 400:
                    err_txt = sub_resp.text.lower()
                    # Scoped TTS-only API keys legitimately lack user_read while still permitting TTS!
                    if sub_resp.status_code == 401 and "missing_permissions" in err_txt and "user_read" in err_txt:
                        voices_resp = client.get(f"{ELEVENLABS_BASE}/voices", headers=headers)
                        voices_ok = voices_resp.status_code == 200
                        voice_count = len(voices_resp.json().get("voices", [])) if voices_ok else 0
                        return {
                            "ok": True,
                            "provider": "elevenlabs",
                            "tier": "scoped_key",
                            "status": "scoped_key",
                            "message": (
                                "ElevenLabs API key accepted, but 'user_read' permission is restricted on this scoped key. "
                                "Remote quota lookup unavailable; manual Voice ID is supported and SHA256 cache protects usage."
                            ),
                            "quota": {
                                "tier": "scoped_key",
                                "character_count": None,
                                "character_limit": None,
                                "remaining_characters": None,
                                "paid_overage_blocked": True,
                            },
                            "capabilities": {
                                "tts": True,
                                "user_read": False,
                                "voices_read": voices_ok,
                                "voice_count": voice_count,
                                "voice_audition": True,
                                "sfx_generation": False,
                                "sfx_note": "Scoped key lacks quota inspection; optional SFX kept gated.",
                            },
                        }
                    return {
                        "ok": False,
                        "provider": "elevenlabs",
                        "status": f"http_{sub_resp.status_code}",
                        "message": self._parse_api_error(sub_resp),
                        "quota": None,
                        "capabilities": {"tts": False, "voice_audition": False, "sfx_generation": False},
                    }
                sub = sub_resp.json()

                voices_resp = client.get(f"{ELEVENLABS_BASE}/voices", headers=headers)
                voices_ok = voices_resp.status_code == 200
                voice_count = len(voices_resp.json().get("voices", [])) if voices_ok else 0

            char_count = int(sub.get("character_count", 0))
            char_limit = int(sub.get("character_limit", 0))
            remaining = max(0, char_limit - char_count)
            tier = str(sub.get("tier", "free"))
            can_extend = bool(sub.get("can_extend_character_limit", False))
            # Free tier accounts restrict sound effects or commercial/custom clone access depending on plan
            sfx_likely = tier.lower() not in ("free", "starter_free")

            return {
                "ok": True,
                "provider": "elevenlabs",
                "tier": tier,
                "status": sub.get("status", "active"),
                "message": (
                    f"Connected cleanly ({tier} tier). {remaining:,} / {char_limit:,} characters remaining."
                ),
                "quota": {
                    "tier": tier,
                    "character_count": char_count,
                    "character_limit": char_limit,
                    "remaining_characters": remaining,
                    "can_extend_character_limit": can_extend,
                    "next_reset_unix": sub.get("next_character_count_reset_unix"),
                    "paid_overage_blocked": True,
                },
                "capabilities": {
                    "tts": remaining > 0,
                    "voices_read": voices_ok,
                    "voice_count": voice_count,
                    "voice_audition": voices_ok and remaining > 0,
                    "sfx_generation": sfx_likely,
                    "sfx_note": (
                        "Optional opt-in SFX available on paid plans (quota checked before call)."
                        if sfx_likely
                        else "Free tier detected: SFX generation disabled/unassumed; local procedural SFX active."
                    ),
                },
            }
        except Exception as e:
            return {
                "ok": False,
                "provider": "elevenlabs",
                "status": "network_error",
                "message": f"Network/connection error reaching ElevenLabs API: {e}",
                "quota": None,
                "capabilities": {"tts": False, "voice_audition": False, "sfx_generation": False},
            }

    def list_voices(self) -> Dict[str, Any]:
        headers = self._headers()
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.get(f"{ELEVENLABS_BASE}/voices", headers=headers)
            if resp.status_code >= 400:
                return {"ok": False, "provider": "elevenlabs", "message": self._parse_api_error(resp), "voices": []}
            raw = resp.json().get("voices", [])
            voices = [
                {
                    "voice_id": v.get("voice_id"),
                    "name": v.get("name"),
                    "category": v.get("category", "premade"),
                    "labels": v.get("labels", {}),
                    "preview_url": v.get("preview_url"),
                }
                for v in raw
            ]
            return {"ok": True, "provider": "elevenlabs", "voices": voices}

    def _voice_settings_payload(self, segment: Dict[str, Any], settings: AudioStudioSettings) -> Dict[str, Any]:
        d = segment.get("direction") or {}
        # Blend global settings slightly with per-scene expression bounds while keeping speed safe
        stability = max(0.15, min(0.95, float(settings.stability)))
        similarity = float(settings.similarity_boost)
        style = max(0.0, min(0.85, float(settings.style)))
        if d.get("energy") in ("sudden_shock_comedy", "fast_excited", "chaotic_climax_payoff"):
            style = min(0.85, style + 0.08)
        return {
            "stability": round(stability, 3),
            "similarity_boost": round(similarity, 3),
            "style": round(style, 3),
            "use_speaker_boost": bool(settings.use_speaker_boost),
            "speed": round(max(0.7, min(1.2, float(settings.speaking_speed))), 2),
        }

    def _cache_key(self, text: str, settings: AudioStudioSettings, vs: Dict[str, Any]) -> str:
        return _sha256_key({
            "provider": "elevenlabs",
            "voice_id": settings.elevenlabs_voice_id,
            "model_id": settings.elevenlabs_model_id,
            "voice_settings": vs,
            "text": text,
        })

    def estimate_quota(
        self,
        segments: List[Dict[str, Any]],
        settings: AudioStudioSettings,
        cache_dir: Optional[Path] = None,
        force_regen: bool = False,
    ) -> Dict[str, Any]:
        cdir = cache_dir or self.cache_root
        items = []
        total_chars = 0
        uncached_chars = 0
        for seg in segments:
            text = seg.get("elevenlabs_normalized_text") or seg.get("roman_text", "")
            vs = self._voice_settings_payload(seg, settings)
            key = self._cache_key(text, settings, vs)
            cached = (cdir / f"{key}.wav").exists() and not force_regen
            chars = len(text)
            total_chars += chars
            uncached = 0 if cached else chars
            uncached_chars += uncached
            items.append({
                "scene": seg["scene"],
                "characters": chars,
                "cached": cached,
                "uncached_characters": uncached,
            })

        conn = self.test_connection() if self.settings_mgr.get_elevenlabs_api_key() else {"ok": False, "quota": None}
        q = conn.get("quota") or {}
        rem = q.get("remaining_characters")
        within_quota = True if rem is None else (uncached_chars <= rem)

        return {
            "provider": "elevenlabs",
            "connected": bool(conn.get("ok")),
            "tier": q.get("tier", "unknown"),
            "total_characters": total_chars,
            "uncached_characters": uncached_chars,
            "estimated_cost_characters": uncached_chars,
            "remaining_characters": rem,
            "character_limit": q.get("character_limit"),
            "within_quota": within_quota if conn.get("ok") else (uncached_chars == 0),
            "scenes": items,
        }

    def synthesize_segment(
        self,
        scene_id: int,
        segment: Dict[str, Any],
        output_wav: Path,
        settings: AudioStudioSettings,
        cache_dir: Optional[Path] = None,
        force_regen: bool = False,
    ) -> Dict[str, Any]:
        cdir = cache_dir or self.cache_root
        cdir.mkdir(parents=True, exist_ok=True)
        text = segment.get("elevenlabs_normalized_text") or segment.get("roman_text", "")
        vs = self._voice_settings_payload(segment, settings)
        key = self._cache_key(text, settings, vs)
        cached_wav = cdir / f"{key}.wav"

        output_wav.parent.mkdir(parents=True, exist_ok=True)
        if cached_wav.exists() and not force_regen:
            shutil.copy2(cached_wav, output_wav)
            dur = _ffprobe_duration(output_wav)
            return {
                "scene": scene_id,
                "provider": "elevenlabs",
                "voice_id": settings.elevenlabs_voice_id,
                "wav": str(output_wav),
                "duration": dur,
                "cached": True,
                "chars_spent": 0,
                "cache_key": key,
            }

        # Strict quota verification BEFORE calling TTS endpoint when user_read quota is exposed
        conn = self.test_connection()
        if not conn.get("ok"):
            raise ProviderUnavailableError(conn.get("message", "ElevenLabs connection failed."))
        rem = (conn.get("quota") or {}).get("remaining_characters")
        if rem is not None and len(text) > rem:
            raise QuotaExceededError(
                f"Blocked ElevenLabs TTS call: Scene {scene_id} needs {len(text)} chars, only {rem} remaining on tier '{conn.get('tier')}'."
            )

        headers = self._headers()
        headers["Accept"] = "audio/mpeg"
        headers["Content-Type"] = "application/json"
        body = {
            "text": text,
            "model_id": settings.elevenlabs_model_id or "eleven_multilingual_v2",
            "voice_settings": {
                "stability": vs["stability"],
                "similarity_boost": vs["similarity_boost"],
                "style": vs["style"],
                "use_speaker_boost": vs["use_speaker_boost"],
                "speed": vs["speed"],
            },
        }
        url = f"{ELEVENLABS_BASE}/text-to-speech/{settings.elevenlabs_voice_id}"
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(url, headers=headers, json=body)
            if resp.status_code >= 400:
                if resp.status_code in (402, 429) and "quota" in resp.text.lower():
                    raise QuotaExceededError(self._parse_api_error(resp))
                raise ProviderUnavailableError(self._parse_api_error(resp))
            api_char_cost = resp.headers.get("character-cost")

        tmp_mp3 = output_wav.with_name(f"el_tmp_{key}.mp3")
        tmp_mp3.write_bytes(resp.content)
        dur = _normalize_to_wav(tmp_mp3, cached_wav)
        if tmp_mp3.exists():
            tmp_mp3.unlink()
        shutil.copy2(cached_wav, output_wav)
        return {
            "scene": scene_id,
            "provider": "elevenlabs",
            "voice_id": settings.elevenlabs_voice_id,
            "wav": str(output_wav),
            "duration": dur,
            "cached": False,
            "chars_spent": int(api_char_cost) if (api_char_cost and api_char_cost.isdigit()) else len(text),
            "cache_key": key,
        }

    def audition(
        self,
        text: str,
        output_wav: Path,
        settings: AudioStudioSettings,
        cache_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        seg = {
            "scene": 0,
            "elevenlabs_normalized_text": text,
            "direction": {"energy": "playful_curious"},
        }
        return self.synthesize_segment(0, seg, output_wav, settings, cache_dir=cache_dir, force_regen=False)


class ElevenLabsSFXProvider:
    """Optional ElevenLabs SFX provider with quota estimate, deduplicating cache, and explicit approval."""

    def __init__(self, settings_mgr: AudioSettingsManager, cache_root: Optional[Path] = None, timeout: float = 30.0):
        self.settings_mgr = settings_mgr
        self.cache_root = cache_root or (CACHE_DIR / "elevenlabs_sfx")
        self.cache_root.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout

    def estimate_sfx(self, prompt: str, duration_seconds: float = 1.5) -> Dict[str, Any]:
        key = _sha256_key({"prompt": prompt.strip(), "duration": round(duration_seconds, 2)})
        cached = (self.cache_root / f"{key}.wav").exists()
        # ElevenLabs sound generation bills approx ~200 chars/credit equivalent per request when not cached
        return {
            "prompt": prompt,
            "duration_seconds": round(duration_seconds, 2),
            "cached": cached,
            "cache_key": key,
            "estimated_cost_note": "0 credits (cached)" if cached else "Requires ElevenLabs SFX allowance (~100-300 char credit eq.)",
        }

    def generate_sfx(
        self,
        prompt: str,
        output_wav: Path,
        duration_seconds: float = 1.5,
        prompt_influence: float = 0.45,
        approved: bool = False,
    ) -> Dict[str, Any]:
        settings = self.settings_mgr.load_settings()
        key = _sha256_key({"prompt": prompt.strip(), "duration": round(duration_seconds, 2)})
        cached_wav = self.cache_root / f"{key}.wav"
        output_wav.parent.mkdir(parents=True, exist_ok=True)

        if cached_wav.exists():
            shutil.copy2(cached_wav, output_wav)
            return {"ok": True, "cached": True, "wav": str(output_wav), "fallback_used": False}

        if not settings.elevenlabs_sfx_enabled:
            return {"ok": False, "cached": False, "reason": "ElevenLabs SFX disabled in settings; use local CC0 library.", "fallback_used": True}

        if not approved:
            return {"ok": False, "cached": False, "reason": "Explicit approval required before ElevenLabs SFX spend.", "fallback_used": True}

        el = ElevenLabsProvider(self.settings_mgr)
        conn = el.test_connection()
        if not conn.get("ok") or not conn.get("capabilities", {}).get("sfx_generation"):
            return {
                "ok": False,
                "cached": False,
                "reason": conn.get("capabilities", {}).get("sfx_note") or conn.get("message", "SFX unsupported on tier"),
                "fallback_used": True,
            }

        api_key = self.settings_mgr.get_elevenlabs_api_key()
        headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
        body = {
            "text": prompt,
            "duration_seconds": max(0.5, min(10.0, float(duration_seconds))),
            "prompt_influence": float(prompt_influence),
        }
        try:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(f"{ELEVENLABS_BASE}/sound-generation", headers=headers, json=body)
                if resp.status_code >= 400:
                    return {"ok": False, "reason": el._parse_api_error(resp), "fallback_used": True}
            tmp_mp3 = output_wav.with_name(f"elsfx_{key}.mp3")
            tmp_mp3.write_bytes(resp.content)
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", str(tmp_mp3), "-ar", str(SR), "-ac", "2", str(cached_wav)],
                check=True,
            )
            if tmp_mp3.exists():
                tmp_mp3.unlink()
            shutil.copy2(cached_wav, output_wav)
            return {"ok": True, "cached": False, "wav": str(output_wav), "fallback_used": False}
        except Exception as e:
            return {"ok": False, "reason": str(e), "fallback_used": True}


class KokoroLocalProvider(TTSProvider):
    """100% offline local CPU Hindi TTS using Kokoro-82M ONNX (8 GB RAM safe, zero API/network)."""

    provider_id = "kokoro_local"
    FACELESS_PY = Path(r"C:\Users\HP\.faceless-shorts\venv\Scripts\python.exe")
    KOKORO_MODEL = Path(r"C:\Users\HP\.faceless-shorts\kokoro\kokoro-v1.0.onnx")
    KOKORO_VOICES = Path(r"C:\Users\HP\.faceless-shorts\kokoro\voices-v1.0.bin")

    def __init__(self, cache_root: Optional[Path] = None):
        self.cache_root = cache_root or (CACHE_DIR / "kokoro_local")
        self.cache_root.mkdir(parents=True, exist_ok=True)

    def _is_ready(self) -> bool:
        return self.FACELESS_PY.exists() and self.KOKORO_MODEL.exists() and self.KOKORO_VOICES.exists()

    def test_connection(self) -> Dict[str, Any]:
        ready = self._is_ready()
        return {
            "ok": ready,
            "provider": "kokoro_local",
            "tier": "offline_local_cpu",
            "status": "ready" if ready else "missing_model",
            "message": (
                "Offline Kokoro-82M ONNX Hindi CPU engine ready (0 internet / 0 API cost)."
                if ready else "Kokoro ONNX model or venv missing under ~/.faceless-shorts."
            ),
            "quota": {"unlimited_local_fallback": True, "remaining_characters": None, "character_limit": None},
            "capabilities": {"tts": ready, "voice_audition": ready, "sfx_generation": False},
        }

    def list_voices(self) -> Dict[str, Any]:
        return {
            "ok": self._is_ready(),
            "provider": "kokoro_local",
            "voices": [
                {"voice_id": "hm_omega", "name": "Kokoro Hindi Male (hm_omega - Offline)", "category": "local_onnx"},
                {"voice_id": "hm_psi", "name": "Kokoro Hindi Male (hm_psi - Offline)", "category": "local_onnx"},
                {"voice_id": "hf_alpha", "name": "Kokoro Hindi Female (hf_alpha - Offline)", "category": "local_onnx"},
            ],
        }

    def _cache_key(self, text: str, voice_id: str, speed: float) -> str:
        return _sha256_key({"provider": "kokoro_local", "voice_id": voice_id, "speed": round(speed, 2), "text": text})

    def estimate_quota(self, segments, settings, cache_dir=None, force_regen=False) -> Dict[str, Any]:
        total = sum(len(s.get("tts_text") or s.get("roman_text", "")) for s in segments)
        return {
            "provider": "kokoro_local",
            "total_characters": total,
            "uncached_characters": 0,
            "estimated_cost_characters": 0,
            "within_quota": True,
            "remaining_characters": None,
            "tier": "offline_local_cpu",
            "scenes": [{"scene": s["scene"], "characters": len(s.get("tts_text") or ""), "cached": True, "uncached_characters": 0} for s in segments],
        }

    def synthesize_segment(self, scene_id, segment, output_wav, settings, cache_dir=None, force_regen=False) -> Dict[str, Any]:
        if not self._is_ready():
            raise ProviderUnavailableError("Local Kokoro ONNX engine not found under ~/.faceless-shorts.")
        cdir = cache_dir or self.cache_root
        cdir.mkdir(parents=True, exist_ok=True)
        voice_id = getattr(settings, "kokoro_voice_id", "hm_omega") or "hm_omega"
        text = segment.get("tts_text") or segment.get("roman_text", "")
        speed = float(getattr(settings, "speaking_speed", 1.0))
        key = self._cache_key(text, voice_id, speed)
        cached_wav = cdir / f"{key}.wav"
        output_wav.parent.mkdir(parents=True, exist_ok=True)
        if cached_wav.exists() and not force_regen:
            shutil.copy2(cached_wav, output_wav)
            return {"scene": scene_id, "provider": "kokoro_local", "voice_id": voice_id, "wav": str(output_wav),
                    "duration": _ffprobe_duration(output_wav), "cached": True, "chars_spent": 0, "cache_key": key}
        raw_wav = output_wav.with_name(f"kokoro_tmp_{key}.wav")
        code = (
            "import numpy as np; from scipy.io import wavfile; from kokoro_onnx import Kokoro; "
            f"k = Kokoro(r'{self.KOKORO_MODEL}', r'{self.KOKORO_VOICES}'); "
            f"s, sr = k.create({json.dumps(text, ensure_ascii=False)}, voice='{voice_id}', speed={speed}, lang='hi'); "
            "fl = np.asarray(s, dtype=np.float32); fl = fl / (np.max(np.abs(fl)) + 1e-8) * 0.92; "
            f"wavfile.write(r'{raw_wav}', sr, (fl * 32767.0).astype(np.int16))"
        )
        subprocess.run([str(self.FACELESS_PY), "-c", code], check=True)
        dur = _normalize_to_wav(raw_wav, cached_wav)
        if raw_wav.exists():
            raw_wav.unlink()
        shutil.copy2(cached_wav, output_wav)
        return {"scene": scene_id, "provider": "kokoro_local", "voice_id": voice_id, "wav": str(output_wav),
                "duration": dur, "cached": False, "chars_spent": 0, "cache_key": key}

    def audition(self, text, output_wav, settings, cache_dir=None) -> Dict[str, Any]:
        return self.synthesize_segment(0, {"scene": 0, "tts_text": text}, output_wav, settings, cache_dir=cache_dir)


def get_provider(
    settings_mgr: Optional[AudioSettingsManager] = None,
    allow_fallback: bool = True,
) -> TTSProvider:
    """Resolve active TTS provider; ElevenLabs is strictly optional and defaults cleanly to free/local Edge TTS."""
    mgr = settings_mgr or AudioSettingsManager()
    st = mgr.load_settings()
    if st.provider == "kokoro_local":
        kp = KokoroLocalProvider()
        if kp.test_connection().get("ok") or not allow_fallback:
            return kp
        return EdgeTTSProvider()
    if st.provider == "elevenlabs":
        if mgr.get_elevenlabs_api_key():
            return ElevenLabsProvider(mgr)
        if not allow_fallback:
            raise ProviderUnavailableError("ElevenLabs selected without configured API key.")
    return EdgeTTSProvider()

