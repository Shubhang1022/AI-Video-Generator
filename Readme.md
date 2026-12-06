# 🎬 AI Video Creation & Editing Studio Toolkit

**Multi-engine programmatic video production toolkit for vertical Shorts/Reels (`9:16`) and widescreen films (`16:9`) — combining Three.js blocky animation, code-drawn vector/shader cinema, HTML/GSAP motion graphics, React/Remotion compositions, automated talking-head editing, local/cloud neural voice synthesis, and multi-stem audio mixing.**

Whether you are producing story-driven Roblox shorts, 2D editorial explainers, art-stylized code films, UI product promos, or edited talking-head videos, this workspace provides reusable assets, deterministic renderers, and 34 modular agent skills under one unified pipeline.

---

## 🖼️ Output Video Showcase

Frames and cover thumbnails generated across the toolkit's pipelines (stored locally under `Output/cover pages/`):

### Featured Render — *The Boy With Zero Power* (`roblox-shorts-v3.8`)
Rendered in 1080×1920 @ 30 FPS from [`Output/videos/the_boy_with_zero_power_v38_final_v2.mp4`](Output/videos/the_boy_with_zero_power_v38_final_v2.mp4) using the standalone Three.js engine, dynamic procedural sky/cloud/weather dome ([`dynamic-sky.js`](.agents/skills/roblox-shorts-v3.8/template/custom/dynamic-sky.js)), ElevenLabs dialogue stems, and clean multi-stem audio mixing:

<p align="center">
  <img src="Output/cover%20pages/the_boy_with_zero_power_v38_showcase.jpg" width="820" alt="The Boy With Zero Power 4-panel showcase — Sunlit Metro City, Power Testing Arena, Cloud Buildup, and Bedroom Moon Climax">
</p>

### Multi-Engine Visual Gallery

<table>
  <tr>
    <td align="center" width="33%">
      <img src="Output/cover%20pages/slow_city_ep1_cover.jpg" width="210" alt="Slow City Episode 1 cover"><br>
      <sub><b>Slow City Ep. 1</b> (9:16)<br>3D Blocky World · Remotion &amp; Audio Studio</sub>
    </td>
    <td align="center" width="33%">
      <img src="Output/cover%20pages/huss_huss_shadow_cover.jpg" width="210" alt="Huss Huss Shadow cover"><br>
      <sub><b>Huss Huss Shadow</b> (9:16)<br>3D Dialogue Acting &amp; Neon Pill Captions</sub>
    </td>
    <td align="center" width="33%">
      <img src="Output/cover%20pages/smallest_pokemon_part2_cover.jpg" width="210" alt="Smallest Pokémon Part 2 cover"><br>
      <sub><b>Smallest Pokémon Part 2</b> (9:16)<br>Custom 3D Tournament Arena &amp; Creatures</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <img src="Output/cover%20pages/zero_dollar_city_part5_cover.png" width="210" alt="Zero Dollar City Finale cover"><br>
      <sub><b>Zero Dollar City: The Finale</b> (9:16)<br>3D Characters + HUD Infographic Overlay</sub>
    </td>
    <td align="center" colspan="2">
      <img src="Output/cover%20pages/the_hotel_checked_out_scene1_cover.png" width="420" alt="The Hotel That Checked You Out Before You Arrived cover"><br>
      <sub><b>The Hotel That Checked You Out Before You Arrived</b> (16:9)<br>Stylized 3D Suspense Storytelling</sub>
      <br><br>
      <img src="Output/cover%20pages/shubhang_portfolio_style_test_cover.jpg" width="420" alt="Shubhang Portfolio Motion Opener cover"><br>
      <sub><b>Portfolio Opener Style Test</b> (16:9)<br>Motion Studio / Bang Motion (HTML + CSS + GSAP)</sub>
    </td>
  </tr>
</table>

> **Note on Repository Visibility:** Per [`.gitignore`](.gitignore), finished `.mp4` exports (`Output/videos/`), internal reports (`Output/doc/`), and episode covers (`Output/cover pages/*` except whitelisted assets) are excluded from git commits by default while remaining available locally in your workspace.

---

## 🧩 Installed Skills Catalog (`.agents/skills/`)

This workspace includes **34 agent skills** organized across 5 production engines. Each skill lives in `.agents/skills/<skill-name>/` with its own `SKILL.md`, templates, and scripts.

### 1. Roblox & Blocky 3D Story Engines (2)
| Skill | Location | Purpose & Capabilities |
| :--- | :--- | :--- |
| **`roblox-shorts-v3.8`** | [`.agents/skills/roblox-shorts-v3.8`](.agents/skills/roblox-shorts-v3.8) | Standalone Three.js + Puppeteer Chromium `9:16` blocky story engine (`setup.mjs`, `voice.mjs`, `plan-scene.mjs`, `render.mjs`). Auto-generates blocky worlds, avatars with lip-sync, captions, camera cuts, SFX, and voice via Fish Audio, ElevenLabs, or free `msedge-tts`. Requires no Roblox Studio or Blender. |
| **`roblox-story-shorts`** | [`.agents/skills/roblox-story-shorts`](.agents/skills/roblox-story-shorts) | End-to-end director inside live **Roblox Studio MCP** + optional ForgeGUI or free Creator Store assets + local **Kokoro TTS** & `faster-whisper` word timings + deterministic Lua camera/caption engine for OBS capture. |

### 2. Code-Drawn Films, Faceless Shorts, Talking-Head & Motion Studio (4)
| Skill | Location | Purpose & Capabilities |
| :--- | :--- | :--- |
| **`faceless-shorts`** | [`.agents/skills/faceless-shorts`](.agents/skills/faceless-shorts) | Zero-API-cost `9:16` Shorts rendered in code using Kokoro TTS, local Whisper word timings, numpy audio, Canvas/Three.js, and Chromium capture across **7 visual styles**: `deep-dive`, `night-file`, `inside-out`, `stick-story`, `paper-atlas`, `tall-tale`, and `illustrated-storytelling`. |
| **`lemo-opuscar`** | [`.agents/skills/lemo-opuscar`](.agents/skills/lemo-opuscar) | Code-drawn short film & explainer studio featuring **66+ artistic styles** across 11 categories (Oil Impasto, Watercolor Brush, Ink Wash, Ukiyo-e, Satellite Briefing, LiDAR Survey, Exploded Teardown, Risograph, 80s Cel Anime, Blueprint, Sci-Fi HUD, Brick Toy, Low-Poly Island, etc.). |
| **`ai-video-editor`** | [`.agents/skills/ai-video-editor`](.agents/skills/ai-video-editor) | Automated talking-head video editor (English & Hindi): transcribes via local `faster-whisper`, cuts silences and retakes/false starts, adds code-drawn motion graphics in **7 styles** (*Warm Canvas*, *Creator Motion Graphics*, *Clean Tech*, *Software Walkthrough*, *Data Story*, *Chalk Talk*, *Pop Info*), optional captions, and `-14 LUFS` YouTube audio mastering. |
| **`bang-motion`** | [`.agents/skills/bang-motion`](.agents/skills/bang-motion) | Cinematic HTML + CSS + GSAP (+ Three.js) browser motion-graphics architecture (`v1.19.0`), emphasizing continuous camera worlds over slide-deck fades. Powers the workspace's [`motion-engine/`](motion-engine) CLI and Python adapter. |

### 3. HyperFrames Suite — HTML-to-Video & Motion Craft (15)
| Skill | Category | Purpose & Capabilities |
| :--- | :--- | :--- |
| **`hyperframes`** | Core Engine | Primary HTML composition contract (`window.__timelines`, `.clip`, `data-start`, `data-duration`) rendering deterministic launch films, explainers, music videos, charts, maps, and vertical clips. |
| **`hyperframes-cli`** | Core CLI | Commands for scaffolding, linting, contrast/layout auditing (`check`), snapshots (`snapshot`), timeline edits (`timeline`), live Studio (`preview`), and MP4 export (`render`). |
| **`hyperframes-registry`** | Component Catalog | ~450 editable HyperFrames transitions, overlays, titles, kinetic typography, charts, 3D blocks, and camera moves (`npx hyperframes catalog`, `npx hyperframes add`). |
| **`figma`** | Design Import | Imports Figma frames, tokens, SVGs, components, and shader/motion data at build time into `.media/`. |
| **`media-use`** | Media & Audio | Sources/generates avatars, voiceovers, music, SFX, cutouts, colour grades (`media-treatment`), transcription, and `normalize-audio`. |
| **`reverse-any-video`** | Recreation | Rebuilds reference footage frame-by-frame into an editable HyperFrames composition. |
| **`style-sampling`** | Series Adaptation | Produces new episodes matching proven formats (Collage, Finance, Science, 3D Brand, 3D True Crime). |
| **`remotion-to-hyperframes`** | Migration | Ports Remotion, Motion Canvas, Lottie, Three.js, p5.js, Manim, Blender, or After Effects projects into HyperFrames with frame verification. |
| **`slideshow`** | Presentations | Turns compositions into interactive live decks with fragment reveals, hotspots, and presenter notes (`npx hyperframes present`). |
| **`changelog-video`** | Generator | Self-contained weekly square (`1080×1080`) product changelog video builder with VO, mock UI cards, and captions. |
| **`motion-doctrine`** | Motion Law *(internal)* | High-level continuity doctrine: vector continuity, causal motion, Seam Gate enforcement, stillness-before-climax, and ban on idle wobble. |
| **`cut-the-curve`** | Techniques *(internal)* | Five velocity-matched seam transitions (`zoom-through`, `inverse zoom-through`, `cut-the-curve`, `waterfall cut`, `rack-focus blur-cut`) plus waterfall entry and nudge curves. |
| **`seam-craft`** | Render Safety *(internal)* | Wrapper overlap mechanics, final-frame holds, and `#root` background white-flash guards on master timelines. |
| **`captions-overlay`** | Typography *(internal)* | Drop / rail / embed caption overlay model composited cleanly on top of footage without reserving a bottom band. |
| **`oversized-cursor`** | Pointer Technique *(internal)* | Off-screen cursor travel, tip-targeting, and click-ignited UI scene beats. |

### 4. Remotion React Video Framework Suite (13)
Pinned at `@remotion/cli` v4.0.544 via [`skills-lock.json`](skills-lock.json) — see [`REMOTION_DEVELOPMENT_GUIDE.md`](REMOTION_DEVELOPMENT_GUIDE.md):

- **`remotion-best-practices`** — Entry-point architectural router and core Remotion rules.
- **`remotion-create`** — Project scaffolding and `<Composition>` registration.
- **`remotion-markup`** — Frame-accurate React animation (`useCurrentFrame()`, `interpolate()`, `spring()`).
- **`remotion-captions`** — JSON `@remotion/captions`, `.srt` ingestion, and kinetic subtitle rendering.
- **`remotion-studio`** — Live interactive preview and editing (`npx remotion studio`).
- **`remotion-render`** — MP4, still sequence, transparent alpha video, and OpenTimelineIO exports.
- **`remotion-interactivity`** — Zod schemas and editable Remotion Studio sidebar controls.
- **`remotion-maps`** — Mapbox/MapLibre geospatial routes, markers, and travel explainers.
- **`remotion-multimedia`** — Mediabunny audio/video probing and trimming.
- **`remotion-saas`** — `@remotion/player` web embedding and Lambda/cloud rendering.
- **`remotion-docs`** — Official Remotion documentation lookup via Algolia.
- **`remotion-license`** — Licensing compliance and key configuration.
- **`remotion-upgrade`** — Package and skill upgrade workflow.

---

## 📁 Workspace Structure

```text
.
├── .agents/skills/            # All 34 AI production & rendering skills
├── assets/
│   ├── audio/                 # Categorized music, ambience, SFX, voice samples & licenses
│   └── ...
├── core/
│   ├── audio_studio/          # FastAPI Audio & Voice Production Studio (UI + 4-track mixer + ASR)
│   └── tts/                   # Hindi TTS engine (IndicF5 & Chatterbox via Gradio) + voice profiles
├── docs/                      # Motion Studio guide & architecture docs
├── modules/
│   └── hindi_voice_engine/    # Hindi voice configs & synthesis utilities
├── motion-engine/             # Standalone Bang Motion v1.19.0 CLI, templates, vendor GSAP & Remotion bridge
├── tools/                     # Modular sound_designer.py (4-stem LUFS mixer) & audio/frame utilities
├── projects/                  # Local isolated episode/composition working directories (gitignored)
├── Output/
│   ├── videos/                # Final exported .mp4 videos (gitignored)
│   ├── cover pages/           # Thumbnails, contact sheets & showcase images
│   └── doc/                   # Audio stems, .srt subtitles & QA reports (gitignored)
├── .env.example               # API key template (ElevenLabs, etc.)
├── skills-lock.json           # Lockfile for Remotion skills
└── Readme.md
```

---

## 🛠️ Prerequisites & Setup

### 1. System Requirements
- **Node.js `20+`** (`22+` recommended for `npx hyperframes`) and **npm**
- **Python `3.10–3.12+`** (required by Audio Studio, Kokoro/Whisper skills, `tools/sound_designer.py`)
- **FFmpeg & FFprobe** installed and available on `PATH`
  - Windows: `winget install Gyan.FFmpeg`
  - macOS: `brew install ffmpeg`
- **Chromium / Chrome** (downloaded automatically by Puppeteer / Playwright setup scripts where needed)

### 2. Clone & Configure Environment
```bash
git clone <your-fork-or-repo-url>
cd "ANTIGRAVITY AI VIDEOS"

# Copy the environment template and fill in only the keys you use
cp .env.example .env
```

Optional environment variables inside `.env` (never commit `.env`):
```env
ELEVENLABS_API_KEY=            # Optional: ElevenLabs TTS / forced word alignment
ELEVENLABS_DEFAULT_VOICE_ID=   # Optional: default ElevenLabs voice ID
FISH_AUDIO_API_KEY=            # Optional: Fish Audio TTS (used by roblox-shorts-v3.8)
HF_TOKEN=                      # Optional: Hugging Face token for IndicF5 / Chatterbox ZeroGPU quotas
```

> **Zero-cost local mode:** `roblox-shorts-v3.8` (`--provider free` via `msedge-tts`), `faceless-shorts`, `roblox-story-shorts` (Kokoro + faster-whisper), and `ai-video-editor` run without paid API keys.

---

## 🚀 Steps to Run Each Pipeline

### Pipeline 1: Motion Studio (`motion-engine` — HTML/CSS/GSAP Motion Graphics)
See [`docs/MOTION_STUDIO_USER_GUIDE.md`](docs/MOTION_STUDIO_USER_GUIDE.md) for full CLI and Python API examples.

```bash
# 1. Inspect available templates & visual presets
node motion-engine/cli.js list-templates
node motion-engine/cli.js list-presets

# 2. Scaffold a new motion project (opener, typography, promo, explainer, saas, brand, custom)
node motion-engine/cli.js create my-promo --template=promo

# 3. Preview live in browser with timeline scrub bar
node motion-engine/cli.js preview projects/my-promo/index.html

# 4. Capture keyframe snapshots into Output/cover pages/
node motion-engine/cli.js snap projects/my-promo/index.html --times=1.0,3.5,7.0

# 5. Render final MP4 (or fast 0.5x draft) into Output/videos/
node motion-engine/cli.js render projects/my-promo/index.html --output=my_promo_master.mp4 --fps=30
node motion-engine/cli.js render projects/my-promo/index.html --output=my_promo_draft.mp4 --draft
```

---

### Pipeline 2: Roblox Shorts Engine (`.agents/skills/roblox-shorts-v3.8`)
Standalone Three.js + headless Chromium renderer (`9:16` blocky story shorts).

```bash
# 1. First-time dependency + browser + test render setup
cd .agents/skills/roblox-shorts-v3.8/template
node setup.mjs

# 2. Verify voice provider (reads workspace .env, or use free Edge-TTS)
node voice.mjs check
node voice.mjs make --provider free

# 3. Plan scenes from story.json and validate timing
node plan-scene.mjs <story-name>
node render.mjs check

# 4. Inspect stills before full render (outputs stills/sheet.jpg)
node render.mjs stills 1.5,5.0,10.0

# 5. Live browser preview with audio, or full MP4 render
node render.mjs preview
node render.mjs video                # Full 1080x1920 render
node render.mjs video --res 720    # Faster 720p render
node render.mjs video --draft      # Half-FPS draft preview
```

---

### Pipeline 3: Audio & Voice Production Studio (`core/audio_studio` & `tools/`)
Provides a browser UI & REST server for script prep, ElevenLabs/Edge-TTS synthesis, 4-stem mixing (`narration`, `ambience`, `music`, `sfx` with sidechain ducking), and `faster-whisper` caption timing.

```bash
# Create and activate Python virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

# Install core Python audio/studio dependencies
pip install fastapi uvicorn pydantic httpx edge-tts numpy scipy gradio_client

# Launch Audio Studio UI & local API server (http://127.0.0.1:8765)
python -m core.audio_studio.server --port 8765
```

- Modular 4-stem Broadcast LUFS mixer: [`tools/sound_designer.py`](tools/sound_designer.py)
- Neural Hindi TTS (`IndicF5` & `Chatterbox`): [`core/tts/tts_hindi.py`](core/tts/tts_hindi.py)

---

### Pipeline 4: HyperFrames Video Projects (`hyperframes`)
Requires **Node.js 22+** and **FFmpeg**.

```bash
# 1. Initialize a composition workspace
npx hyperframes init projects/my-hyperframes-film --skip-skills --skill=hyperframes
cd projects/my-hyperframes-film

# 2. Lint & run layout/contrast/runtime checks
npx hyperframes lint
npx hyperframes check --json

# 3. Capture PNG inspection snapshots
npx hyperframes snapshot --review

# 4. Preview in Studio or render final MP4
npx hyperframes preview
npx hyperframes render --quality delivery -o ../../Output/videos/my_film.mp4
```

---

### Pipeline 5: Remotion React Video Projects (`projects/<project-name>`)
```bash
cd projects/valorant-cinematic-edit   # or any Remotion project directory
npm install

# Launch interactive Remotion Studio preview
npx remotion studio

# Render composition to Output/videos/
npx remotion render <CompositionId> ../../Output/videos/out.mp4
```

---

### Pipeline 6: Talking-Head AI Video Editor & Code-Drawn Shorts
- **Talking-Head Video Editor (`ai-video-editor`):**
  ```bash
  # Check setup (faster-whisper, playwright, numpy, pillow, Chromium)
  python ".agents/skills/ai-video-editor/scripts/setup.py" --check
  python ".agents/skills/ai-video-editor/scripts/setup.py"

  # Transcribe, cut mistakes/silences, inspect contact sheet, render final MP4
  python ".agents/skills/ai-video-editor/scripts/transcribe.py" "path/to/video.mp4" --lang auto
  python ".agents/skills/ai-video-editor/scripts/cut.py" "<video_edit_dir>" --style warm-canvas --captions yes
  python ".agents/skills/ai-video-editor/scripts/render.py" "<video_edit_dir>" --check
  python ".agents/skills/ai-video-editor/scripts/render.py" "<video_edit_dir>" --stills auto
  python ".agents/skills/ai-video-editor/scripts/render.py" "<video_edit_dir>"
  ```
- **Faceless Shorts (`faceless-shorts`):** Run `bash ".agents/skills/faceless-shorts/scripts/setup.sh"` then `bash ".agents/skills/faceless-shorts/scripts/selftest.sh"` and scaffold a short via `new_video.sh <style> <short-name>`.
- **Lemo-Opuscar (`lemo-opuscar`):** Pick a style slug from `.agents/skills/lemo-opuscar/styles/`, preview stills with `node ".agents/skills/lemo-opuscar/core/render/still.mjs" "<project-path>" <timestamp>`, and render MP4 via `node ".agents/skills/lemo-opuscar/core/render/video.mjs" "<project-path>"`.

---

## 🎧 Audio & Asset Licensing

Permitted reusable audio assets live in [`assets/audio/`](assets/audio) alongside their attribution and license files in [`assets/audio/licenses/`](assets/audio/licenses) (`CC0_1.0_UNIVERSAL.txt`, `FREESOUND_CC0.txt`, `MIXKIT_FREE_LICENSE.txt`, `PIXABAY_LICENSE.txt`) and metadata manifests in [`assets/audio/manifests/`](assets/audio/manifests). Check the license terms before commercial redistribution.

---

## 🤝 Contributing & License

- Keep private episode scripts, raw footage, and credentials (`.env`) out of commits via [`.gitignore`](.gitignore).
- Respect existing skill boundaries and output routing (`Output/videos/` for `.mp4`, `Output/doc/` for stems/subtitles/reports, `Output/cover pages/` for cover art and thumbnails).
- Check [`motion-engine/LICENSE`](motion-engine/LICENSE) and asset-level license notices for third-party component terms.
