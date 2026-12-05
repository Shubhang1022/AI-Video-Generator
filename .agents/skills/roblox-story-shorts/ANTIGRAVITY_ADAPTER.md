# Antigravity Compatibility Adapter — `roblox-story-shorts`

This adapter documents how the original Claude Code / Claude Desktop skill package (`roblox-story-shorts.zip` by Nafay3D) maps to **Antigravity on Windows**, while preserving all 12 original package files and directory structure unmodified.

## 1. Installation Layout vs. Original Skill

| Aspect | Original Package (Claude) | Antigravity Installation |
| :--- | :--- | :--- |
| Install path | `~/.claude/skills/roblox-story-shorts/` or Claude Desktop `.skill` import | `e:\Shubhang\ANTIGRAVITY AI VIDEOS\.agents\skills\roblox-story-shorts\` |
| Frontmatter format | `name`, `description`, `compatibility` in `SKILL.md` | Same `SKILL.md` preserved verbatim (`name` and `description` are parsed natively by Antigravity workspace discovery) |
| Lockfile / Globals | N/A | `skills-lock.json`, `AGENTS.md`, and `~/.gemini/config/` left untouched; existing workspace skills untouched |

All 12 original files (`SKILL.md`, `README.md`, `PROMPT.md`, `assets/CastKit.lua`, `assets/Cinematic.template.lua`, `assets/DrawFace.lua`, `references/gotchas.md`, `references/shot-recipes.md`, `scripts/crop_faces.sh`, `scripts/make_preview.sh`, `scripts/voiceover.py`, `scripts/vo_common.py`) remain unmodified in this directory.

---

## 2. MCP Server & Tool Mapping

`SKILL.md` assumes an active **Roblox Studio MCP** connection (configured in Claude via Studio -> Assistant -> MCP settings) and optionally **ForgeGUI MCP**:

- **Required Roblox Studio MCP tools referenced by the skill:**
  - Studio session & inspection: `list_roblox_studios`, `screen_capture`, `save_place`
  - Scene & script authoring: `execute_luau` (Server vs Client), `multi_edit`, `upload_image`
  - Playtest & preview capture: `start_stop_play`, `video_capture`
  - Free Creator Store assets & AI animations: `search_asset`, `insert_asset`, `generate_animation`
- **Optional ForgeGUI MCP tools (Route A only):**
  - `publication_connections_list`, `generation_model_3d`, `generation_image`, `generation_music`, `generation_sound_effect`, `generation_status`, `publication_status`
- **Antigravity MCP Configuration:**
  - External MCP servers in Antigravity are registered in `C:\Users\HP\.gemini\config\mcp_config.json` / `C:\Users\HP\.gemini\antigravity\mcp_config.json` and executed via Antigravity's `call_mcp_tool` after server discovery.
  - Because Route B avoids ForgeGUI entirely, ForgeGUI MCP is optional. **Roblox Studio + a Roblox Studio MCP server remain mandatory** for world building, `CastKit.lua` / `DrawFace.lua` execution, Studio camera/timeline playback, and `screen_capture` / `video_capture`.

---

## 3. Windows & Runtime Compatibility Notes

1. **Python version (`3.10–3.12` vs default `3.14`):**
   - `SKILL.md` targets Python 3.10–3.12 for `kokoro-onnx`, `soundfile`, and `faster-whisper`.
   - On Windows where default `python` resolves to Python `3.14.0`, create the isolated venv explicitly with Python 3.12:
     ```powershell
     py -3.12 -m venv "$env:USERPROFILE\.roblox-shorts-venv"
     & "$env:USERPROFILE\.roblox-shorts-venv\Scripts\python.exe" -m pip install kokoro-onnx soundfile faster-whisper
     ```
2. **Bash scripts (`.sh`) on Windows:**
   - Bare `bash` on Windows can resolve to `C:\Windows\System32\bash.exe` / `WindowsApps\bash.exe`.
   - Run `scripts/make_preview.sh` and `scripts/crop_faces.sh` using Git Bash instead:
     ```powershell
     & "C:\Program Files\Git\bin\bash.exe" "scripts/make_preview.sh" ...
     ```
   - Ensure `python` and `ffmpeg`/`ffprobe` are resolvable on PATH inside Git Bash (since `make_preview.sh` calls `python -c ...`, `ffmpeg`, and `ffprobe`), and pass forward-slash or quoted paths safely.
3. **OBS Manual Final Take:**
   - The skill delegates final 60 fps 1080p capture to OBS (not Studio MCP's 30 s / ~10 fps `video_capture`). Verify OBS Studio is installed when running final takes.

