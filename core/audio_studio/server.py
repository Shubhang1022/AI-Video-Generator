"""
Local FastAPI Server for Audio & Voice Production Settings Studio.
Zero API key exposure to frontend; reads/writes ELEVENLABS_API_KEY solely via `.env`.
Run: `python -m core.audio_studio.server --port 8765`
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from .config import AudioSettingsManager, STUDIO_ROOT
from .pipeline import AudioProductionPipeline
from .sfx_library import get_library_catalog
from .tts_providers import (
    EdgeTTSProvider,
    ElevenLabsProvider,
    ElevenLabsSFXProvider,
    KokoroLocalProvider,
    ProviderUnavailableError,
    QuotaExceededError,
)

UI_HTML = Path(__file__).resolve().parent / "ui" / "index.html"

app = FastAPI(title="AI Video Studio — Audio & Voice Production Studio", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

settings_mgr = AudioSettingsManager()


def _pipeline(project_rel: Optional[str] = None) -> AudioProductionPipeline:
    st = settings_mgr.load_settings()
    return AudioProductionPipeline(project_rel=project_rel or st.active_project, settings_mgr=settings_mgr)


class ApiKeyBody(BaseModel):
    api_key: str


class SettingsPatch(BaseModel):
    provider: Optional[str] = None
    elevenlabs_voice_id: Optional[str] = None
    elevenlabs_model_id: Optional[str] = None
    edge_voice_id: Optional[str] = None
    speaking_speed: Optional[float] = None
    stability: Optional[float] = None
    similarity_boost: Optional[float] = None
    style: Optional[float] = None
    use_speaker_boost: Optional[bool] = None
    bgm_intensity: Optional[float] = None
    sfx_intensity: Optional[float] = None
    ambience_intensity: Optional[float] = None
    narration_volume_db: Optional[float] = None
    auto_ducking: Optional[bool] = None
    ducking_db: Optional[float] = None
    elevenlabs_sfx_enabled: Optional[bool] = None
    active_project: Optional[str] = None


class AuditionBody(BaseModel):
    text: Optional[str] = None


class RegenSceneBody(BaseModel):
    force_regen: bool = True


class SfxOptionalBody(BaseModel):
    prompt: str
    duration_seconds: float = 1.5
    approved: bool = False


class ScriptUpdateBody(BaseModel):
    scenes: List[Dict[str, Any]]


@app.get("/", response_class=HTMLResponse)
def studio_home():
    if not UI_HTML.exists():
        raise HTTPException(status_code=404, detail="UI file missing")
    return UI_HTML.read_text(encoding="utf-8")


@app.get("/api/health")
def health():
    return {"ok": True, "studio_root": str(STUDIO_ROOT)}


@app.get("/api/settings")
def get_settings():
    return settings_mgr.get_public_payload()


@app.post("/api/settings")
def update_settings(patch: SettingsPatch):
    updated = settings_mgr.update_settings(patch.model_dump(exclude_none=True))
    return {"ok": True, "settings": updated.to_public_dict(), "credentials": settings_mgr.get_key_status()}


@app.post("/api/credentials")
def save_api_key(body: ApiKeyBody):
    try:
        status = settings_mgr.set_elevenlabs_api_key(body.api_key)
        return {"ok": True, "credentials": status}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/credentials")
def delete_api_key():
    return {"ok": True, "credentials": settings_mgr.clear_elevenlabs_api_key()}


@app.post("/api/connection/test")
def test_connection():
    st = settings_mgr.load_settings()
    if st.provider == "kokoro_local":
        return KokoroLocalProvider().test_connection()
    if st.provider == "elevenlabs":
        return ElevenLabsProvider(settings_mgr).test_connection()
    return EdgeTTSProvider().test_connection()


@app.post("/api/connection/test-elevenlabs")
def test_elevenlabs_direct():
    return ElevenLabsProvider(settings_mgr).test_connection()


@app.get("/api/voices")
def list_voices():
    st = settings_mgr.load_settings()
    try:
        if st.provider == "kokoro_local":
            return KokoroLocalProvider().list_voices()
        if st.provider == "elevenlabs":
            return ElevenLabsProvider(settings_mgr).list_voices()
        return EdgeTTSProvider().list_voices()
    except ProviderUnavailableError as e:
        return {"ok": False, "provider": st.provider, "message": str(e), "voices": []}


@app.get("/api/quota")
def quota_estimate(force_regen: bool = Query(default=False)):
    return _pipeline().estimate_quota(force_regen=force_regen)


@app.get("/api/script")
def get_script():
    pipe = _pipeline()
    scenes = pipe.get_prepared_script()
    meta_path = pipe.vo_dir / "vo_scenes_meta.json"
    meta = {int(x["scene"]): x for x in json.loads(meta_path.read_text(encoding="utf-8"))} if meta_path.exists() else {}
    return {"ok": True, "project": settings_mgr.load_settings().active_project, "scenes": scenes, "vo_meta": meta}


@app.post("/api/script")
def save_script(body: ScriptUpdateBody):
    scenes = _pipeline().save_script(body.scenes)
    return {"ok": True, "scenes": scenes}


@app.post("/api/audition")
def audition_voice(body: AuditionBody):
    try:
        res = _pipeline().generate_audition(body.text)
        rel = Path(res["wav"]).resolve().relative_to(STUDIO_ROOT.resolve()).as_posix()
        res["audio_url"] = f"/api/media?path={rel}"
        return {"ok": True, **res}
    except (QuotaExceededError, ProviderUnavailableError) as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/vo/scene/{scene_num}")
def regenerate_scene_vo(scene_num: int, body: RegenSceneBody):
    try:
        res = _pipeline().generate_scene_vo(scene_num, force_regen=body.force_regen)
        rel = Path(res["wav"]).resolve().relative_to(STUDIO_ROOT.resolve()).as_posix()
        res["audio_url"] = f"/api/media?path={rel}"
        return {"ok": True, **res}
    except (QuotaExceededError, ProviderUnavailableError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/vo/generate-all")
def generate_all_vo(force_regen: bool = Query(default=False)):
    try:
        return _pipeline().generate_all_vo(force_regen=force_regen)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/mix")
def build_mix(regenerate_timeline: bool = Query(default=False)):
    pipe = _pipeline()
    res = pipe.mix_all_tracks(regenerate_timeline=regenerate_timeline)
    urls = {}
    for k, v in res["stems"].items():
        rel = Path(v).resolve().relative_to(STUDIO_ROOT.resolve()).as_posix()
        urls[k] = f"/api/media?path={rel}"
    res["audio_urls"] = urls
    return res


@app.post("/api/captions/sync")
def sync_captions():
    return _pipeline().sync_captions()


@app.post("/api/preview/av-test")
def render_av_test(start_sec: float = Query(default=27.6)):
    res = _pipeline().render_short_av_preview(start_sec=start_sec)
    rel = Path(res["preview_mp4"]).resolve().relative_to(STUDIO_ROOT.resolve()).as_posix()
    res["video_url"] = f"/api/media?path={rel}"
    return res


@app.get("/api/qc")
def get_qc():
    return _pipeline().run_qc_checks()


@app.get("/api/library")
def audio_library():
    return get_library_catalog()


@app.get("/api/timeline")
def get_timeline():
    pipe = _pipeline()
    tl_path = pipe.ensure_audio_library_and_timeline(overwrite_timeline=False)
    return json.loads(tl_path.read_text(encoding="utf-8"))


@app.post("/api/sfx/optional-elevenlabs")
def optional_el_sfx(body: SfxOptionalBody):
    prov = ElevenLabsSFXProvider(settings_mgr)
    if not body.approved:
        return {"ok": False, "needs_approval": True, "estimate": prov.estimate_sfx(body.prompt, body.duration_seconds)}
    pipe = _pipeline()
    out_wav = pipe.project_dir / "data" / "sfx" / "el_custom_sfx.wav"
    return prov.generate_sfx(body.prompt, out_wav, duration_seconds=body.duration_seconds, approved=True)


@app.get("/api/media")
def serve_media(path: str):
    target = (STUDIO_ROOT / path).resolve()
    if not str(target).startswith(str(STUDIO_ROOT.resolve())) or not target.exists() or target.is_dir():
        raise HTTPException(status_code=404, detail="Media file not found")
    # Block access to secret files completely!
    if target.name.startswith(".env") or target.suffix in (".key", ".pem"):
        raise HTTPException(status_code=403, detail="Forbidden")
    return FileResponse(str(target), headers={"Cache-Control": "no-store"})


def main():
    parser = argparse.ArgumentParser(description="AI Video Studio — Audio & Voice Production Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()

