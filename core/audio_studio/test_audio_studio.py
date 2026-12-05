"""Automated verification suite for core/audio_studio backend, security, quota guard, SFX & FastAPI routes."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

STUDIO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(STUDIO_ROOT))

from core.audio_studio.config import AudioSettingsManager, AudioStudioSettings
from core.audio_studio.hinglish import prepare_hinglish_segments
from core.audio_studio.tts_providers import (
    ElevenLabsProvider,
    ElevenLabsSFXProvider,
    QuotaExceededError,
    get_provider,
)
from core.audio_studio.server import app


def test_credential_isolation():
    with tempfile.TemporaryDirectory() as tmp:
        tp = Path(tmp)
        mgr = AudioSettingsManager(settings_path=tp / "s.json", env_path=tp / ".env")
        fake_secret = "sk_test_99887766554433221100abcdef"
        status = mgr.set_elevenlabs_api_key(fake_secret)
        assert status["has_api_key"] is True
        assert fake_secret not in status["masked_key"]
        assert fake_secret not in (tp / "s.json").read_text(encoding="utf-8")
        pub = json.dumps(mgr.get_public_payload())
        assert fake_secret not in pub
        mgr.update_settings({"api_key": "should_be_ignored", "provider": "elevenlabs"})
        assert "should_be_ignored" not in (tp / "s.json").read_text(encoding="utf-8")
        mgr.clear_elevenlabs_api_key()
        assert mgr.get_elevenlabs_api_key() == ""
    print("[PASS] Credential backend-only isolation & masking verified.")


def test_elevenlabs_quota_and_errors():
    import os
    prev_env = os.environ.get("ELEVENLABS_API_KEY")
    with tempfile.TemporaryDirectory() as tmp:
        try:
            tp = Path(tmp)
            mgr = AudioSettingsManager(settings_path=tp / "s.json", env_path=tp / ".env")
            mgr.set_elevenlabs_api_key("sk_mock_free_tier_key_1234")
            mgr.update_settings({"provider": "elevenlabs"})
            el = ElevenLabsProvider(mgr, cache_root=tp / "el_cache")

            def mock_handler_free(request: httpx.Request) -> httpx.Response:
                if request.url.path.endswith("/user/subscription"):
                    return httpx.Response(200, json={
                        "tier": "free",
                        "character_count": 9950,
                        "character_limit": 10000,
                        "status": "active",
                        "can_extend_character_limit": False,
                    })
                if request.url.path.endswith("/voices"):
                    return httpx.Response(200, json={"voices": [{"voice_id": "v1", "name": "TestVoice"}]})
                return httpx.Response(404)

            transport = httpx.MockTransport(mock_handler_free)
            real_client = httpx.Client

            with patch("core.audio_studio.tts_providers.httpx.Client", lambda **kw: real_client(transport=transport, **kw)):
                conn = el.test_connection()
                assert conn["ok"] is True
                assert conn["quota"]["remaining_characters"] == 50
                assert conn["capabilities"]["sfx_generation"] is False

                segs = prepare_hinglish_segments([{
                    "scene": 1, "slot_start": 0.0, "slot_max_end": 8.0,
                    "roman_text": "Yeh 80 characters se lamba Hinglish text hai jo free quota exceed karega zaroor."
                }])
                est = el.estimate_quota(segs, mgr.load_settings(), cache_dir=tp / "el_cache")
                assert est["within_quota"] is False
                assert est["uncached_characters"] > 50

                try:
                    el.synthesize_segment(1, segs[0], tp / "out.wav", mgr.load_settings(), cache_dir=tp / "el_cache")
                    raise AssertionError("Should have raised QuotaExceededError")
                except QuotaExceededError:
                    pass

                # Verify optional ElevenLabs SFX requires approval & respects free tier block
                sfx_prov = ElevenLabsSFXProvider(mgr, cache_root=tp / "sfx_cache")
                r_unapproved = sfx_prov.generate_sfx("football bounce", tp / "b.wav", approved=False)
                assert r_unapproved["ok"] is False and r_unapproved["fallback_used"] is True
                mgr.update_settings({"elevenlabs_sfx_enabled": True})
                r_free = sfx_prov.generate_sfx("football bounce", tp / "b.wav", approved=True)
                assert r_free["ok"] is False and r_free["fallback_used"] is True
            # Verify scoped TTS-only key (missing user_read) still passes connection check & permits manual voice ID
            def mock_handler_scoped(request: httpx.Request) -> httpx.Response:
                return httpx.Response(401, json={
                    "detail": {"status": "missing_permissions", "message": "missing the permission user_read"}
                })

            scoped_transport = httpx.MockTransport(mock_handler_scoped)
            with patch("core.audio_studio.tts_providers.httpx.Client", lambda **kw: real_client(transport=scoped_transport, **kw)):
                s_conn = el.test_connection()
                assert s_conn["ok"] is True
                assert s_conn["tier"] == "scoped_key"
                assert s_conn["capabilities"]["tts"] is True
                assert s_conn["capabilities"]["user_read"] is False
        finally:
            if prev_env is None:
                os.environ.pop("ELEVENLABS_API_KEY", None)
            else:
                os.environ["ELEVENLABS_API_KEY"] = prev_env
    print("[PASS] ElevenLabs free-tier quota guard, capabilities detection, & SFX fallback verified.")


def test_provider_fallback():
    import os
    prev_env = os.environ.get("ELEVENLABS_API_KEY")
    os.environ.pop("ELEVENLABS_API_KEY", None)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            mgr = AudioSettingsManager(settings_path=tp / "s.json", env_path=tp / ".env")
            mgr.update_settings({"provider": "elevenlabs"})  # no API key stored
            prov = get_provider(mgr, allow_fallback=True)
            assert prov.provider_id == "edge_tts"
    finally:
        if prev_env is not None:
            os.environ["ELEVENLABS_API_KEY"] = prev_env
    with tempfile.TemporaryDirectory() as tmp:
        tp = Path(tmp)
        mgr = AudioSettingsManager(settings_path=tp / "s.json", env_path=tp / ".env")
        mgr.update_settings({"provider": "kokoro_local"})
        prov_k = get_provider(mgr, allow_fallback=True)
        assert prov_k.provider_id in ("kokoro_local", "edge_tts")
        assert Path(mgr.settings_path).exists()
    print("[PASS] Automatic safe fallback to free local Edge TTS & offline Kokoro verified.")


def test_fastapi_endpoints():
    client = TestClient(app)
    r_home = client.get("/")
    assert r_home.status_code == 200 and "Audio & Voice Production Studio" in r_home.text
    r_set = client.get("/api/settings").json()
    assert "settings" in r_set and "credentials" in r_set
    assert "ELEVENLABS_API_KEY" not in r_home.text
    r_conn = client.post("/api/connection/test").json()
    assert r_conn["ok"] is True
    r_q = client.get("/api/quota").json()
    assert r_q["total_characters"] > 500
    r_lib = client.get("/api/library").json()
    assert r_lib["total_assets"] >= 50
    r_qc = client.get("/api/qc").json()
    assert r_qc["ok"] is True
    r_sec = client.get("/api/media?path=.env")
    assert r_sec.status_code in (403, 404)
    print("[PASS] FastAPI studio routes, library API, QC check, and secret-read guard verified.")


if __name__ == "__main__":
    test_credential_isolation()
    test_elevenlabs_quota_and_errors()
    test_provider_fallback()
    test_fastapi_endpoints()
    print("\nALL AUDIO STUDIO TESTS PASSED!")
