"""
Motion Studio Python Adapter (Bang Motion Engine, MIT)
Python interface for AI agents, automation pipelines, and CLI tools.
"""
import os
import sys
import json
import subprocess
from pathlib import Path

# Paths
ENGINE_DIR = Path(__file__).parent.resolve()
STUDIO_ROOT = ENGINE_DIR.parent
TEMPLATES_DIR = ENGINE_DIR / "templates"
PRESETS_FILE = ENGINE_DIR / "styles" / "presets.json"
CLI_JS = ENGINE_DIR / "cli.js"
CAPTURE_MJS = ENGINE_DIR / "renderer" / "capture.mjs"

OUTPUT_VIDEOS = STUDIO_ROOT / "Output" / "videos"
OUTPUT_DOCS = STUDIO_ROOT / "Output" / "doc"
OUTPUT_COVERS = STUDIO_ROOT / "Output" / "cover pages"

for p in (OUTPUT_VIDEOS, OUTPUT_DOCS, OUTPUT_COVERS):
    p.mkdir(parents=True, exist_ok=True)


def list_templates() -> list[dict]:
    """Returns a list of all available motion template schemas."""
    templates = []
    if not TEMPLATES_DIR.exists():
        return templates

    for entry in TEMPLATES_DIR.iterdir():
        if entry.is_dir():
            schema_file = entry / "schema.json"
            if schema_file.exists():
                try:
                    with open(schema_file, "r", encoding="utf-8") as f:
                        templates.append(json.load(f))
                except Exception as e:
                    print(f"Warning: Failed to load {schema_file}: {e}", file=sys.stderr)
    return templates


def get_presets() -> dict:
    """Returns style directions and opener concepts catalog."""
    if not PRESETS_FILE.exists():
        return {}
    with open(PRESETS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def create_project(
    project_name: str,
    template_id: str = "opener",
    parameters: dict = None,
    target_dir: str = None
) -> dict:
    """Scaffolds a new motion project using the Node.js engine."""
    args = ["node", str(CLI_JS), "create", project_name, f"--template={template_id}"]
    if parameters:
        args.append(f"--params={json.dumps(parameters)}")

    res = subprocess.run(args, cwd=str(STUDIO_ROOT), capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Project creation failed: {res.stderr}\n{res.stdout}")

    project_folder = Path(target_dir) / project_name if target_dir else STUDIO_ROOT / "projects" / project_name
    return {
        "success": True,
        "projectName": project_name,
        "projectFolder": str(project_folder),
        "indexPath": str(project_folder / "index.html")
    }


def render_video(
    html_path: str,
    output_filename: str = None,
    fps: int = 30,
    scale: float = 1.0,
    draft: bool = False,
    audio_path: str = None
) -> str:
    """Renders a motion scene HTML file into a master MP4 video."""
    target_html = Path(html_path).resolve()
    if target_html.is_dir():
        target_html = target_html / "index.html"

    if not target_html.exists():
        raise FileNotFoundError(f"HTML entry not found: {target_html}")

    if not output_filename:
        output_filename = f"{target_html.parent.name}.mp4"

    final_output = OUTPUT_VIDEOS / Path(output_filename).name

    args = [
        "node", str(CAPTURE_MJS),
        "video",
        str(target_html),
        str(final_output),
        f"--fps={fps}",
        f"--scale={scale}"
    ]

    if draft:
        args.append("--draft")
    if audio_path:
        args.append(f"--audio={Path(audio_path).resolve()}")

    print(f"Executing Master Motion Render: {' '.join(args)}")
    res = subprocess.run(args, cwd=str(STUDIO_ROOT), capture_output=False)
    if res.returncode != 0:
        raise RuntimeError(f"Video render failed with exit code {res.returncode}")

    return str(final_output)


def capture_snapshots(
    html_path: str,
    timestamps: list[float] = None,
    output_dir: str = None,
    scale: float = 1.0
) -> str:
    """Captures keyframe snapshots to the cover pages directory."""
    target_html = Path(html_path).resolve()
    if target_html.is_dir():
        target_html = target_html / "index.html"

    if not timestamps:
        timestamps = [1.0, 3.5, 7.0]

    final_dir = Path(output_dir) if output_dir else OUTPUT_COVERS
    final_dir.mkdir(parents=True, exist_ok=True)

    args = [
        "node", str(CAPTURE_MJS),
        "snap",
        str(target_html),
        str(final_dir),
        ",".join(str(t) for t in timestamps),
        f"--scale={scale}"
    ]

    res = subprocess.run(args, cwd=str(STUDIO_ROOT), capture_output=False)
    if res.returncode != 0:
        raise RuntimeError(f"Snapshot capture failed with exit code {res.returncode}")

    return str(final_dir)


if __name__ == "__main__":
    templates = list_templates()
    print(f"Motion Studio Python Adapter initialized. Found {len(templates)} templates.")
    for t in templates:
        print(f" - [{t['category'].upper()}] {t['id']}: {t['name']}")

