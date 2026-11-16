# Remotion General-Purpose Creative Development Framework
### Architectural Principles, Multi-Genre Production Doctrine & Agent Skills Reference

---

## 1. Architectural Foundation & Core Principles

This repository maintains **Remotion** as a universal, general-purpose video production and creative development toolkit. Remotion is an open, modular programming framework that turns React, HTML, CSS, Canvas, and WebGL code into programmatic, frame-accurate video.

### 🛡️ Fundamental Rules:
1. **Universal Framework Status:** Remotion must never be restricted to or conflated with any single video series, character universe, or stylistic genre (such as *Zero Dollar City* or *Ai.duniya*).
2. **Pristine Official Skills:** All installed official Remotion Agent Skills in `.agents/skills/` are generic development knowledge. They must never be rewritten, constrained, or modified to fit a specific storyline, character roster, or art style.
3. **Strict Project Isolation:** Every creative project in the repository must maintain independent assets, compositions, configurations, and creative identity. Changes to one project must never impact or break another.
4. **Adaptive Production:** Do not hardcode narrative or visual assumptions. Every new project establishes its own creative identity through its own assets, storyboard, and aesthetic requirements.

---

## 2. Official Remotion Agent Skills Matrix

The official Remotion Agent Skills are installed at [`.agents/skills/`](file:///E:/Shubhang/ANTIGRAVITY%20AI%20VIDEOS/.agents/skills) and tracked via [skills-lock.json](file:///E:/Shubhang/ANTIGRAVITY%20AI%20VIDEOS/skills-lock.json). Codex, Antigravity, Cursor, and other coding agents must consult the appropriate skill before authoring code:

| Skill | Primary Purpose | When to Use |
| :--- | :--- | :--- |
| **`remotion-best-practices`** | Master architectural router | The default entry point. Covers core rules, component extraction, and overall conventions. |
| **`remotion-create`** | Project & composition scaffolding | When creating a new Remotion project, subproject, or registering a new `<Composition>`. |
| **`remotion-markup`** | React markup & animation mechanics | Authoring animations with `useCurrentFrame()`, `interpolate()`, `spring()`, layout, and styling. |
| **`remotion-captions`** | Subtitles & dynamic typography | Working with word-aligned captions, `.srt` parsing, `Caption` types, and kinetic text. |
| **`remotion-studio`** | Interactive preview & live steering | Launching and controlling Remotion Studio (`npx remotion studio`) in browser or sidecars. |
| **`remotion-render`** | Video & still frame export | CLI rendering pipelines, image sequences, transparent video export, and OpenTimelineIO. |
| **`remotion-docs`** | Documentation discovery & APIs | Looking up up-to-date Remotion APIs, props, and official reference documents via Algolia. |
| **`remotion-multimedia`** | In-browser media processing | Probing video/audio dimensions, durations, trimming, and Mediabunny operations. |
| **`remotion-interactivity`** | Studio editability & schema binding | Making compositions editable in Remotion Studio via property controls and Zod schemas. |
| **`remotion-maps`** | Geospatial & travel animation | Animating maps, routes, markers, Mapbox/MapLibre integrations, and geographic explainers. |
| **`remotion-saas`** | Player integration & cloud rendering | Embedding Remotion via `@remotion/player`, Lambda rendering, and web applications. |
| **`remotion-license`** | Commercial licensing & compliance | Checking commercial terms, free license qualification, and passing license keys. |
| **`remotion-upgrade`** | Maintenance & version management | Safely updating Remotion packages, dependencies, and skills. |

---

## 3. Multi-Genre Creative Scope

Remotion supports a vast spectrum of creative, educational, promotional, and artistic formats. The framework must cater equally to all genres:

```
                                  REMOTION CREATIVE SCOPE
  ┌─────────────────────────────┬─────────────────────────────┬─────────────────────────────┐
  │      Narrative & Shorts     │      Explainer & Docs       │     Commercial & Promo      │
  ├─────────────────────────────┼─────────────────────────────┼─────────────────────────────┤
  │ • 3D Character Storytelling │ • Educational Deep Dives    │ • Product Launch Films      │
  │ • 2D Vector Animations      │ • Historical Cut-Paper Maps │ • App UI Demos & Walkthrough│
  │ • Stick-Figure Comedy       │ • Science & Medical X-Rays  │ • Social Media Ads & Promos │
  │ • True Crime & Mystery Noir │ • Data-Driven Charts / Tech │ • Kinetic Typography Reels  │
  └─────────────────────────────┴─────────────────────────────┴─────────────────────────────┘
  ┌─────────────────────────────┬─────────────────────────────┬─────────────────────────────┐
  │     Music & Experimental    │   Interactive & Web Video   │     Hybrid Compositions     │
  ├─────────────────────────────┼─────────────────────────────┼─────────────────────────────┤
  │ • Audio Waveform Visualizers│ • In-Studio Editable Cards  │ • 3D WebGL + 2D Overlay UI  │
  │ • Generative Canvas Art     │ • Dynamic Personalized Video│ • Live-Action Footage + VFX │
  │ • Cyberpunk HUD Interfaces  │ • SaaS Player Embeds        │ • Stylized Editorial Canvas │
  └─────────────────────────────┴─────────────────────────────┴─────────────────────────────┘
```

---

## 4. Prohibition on Hardcoding Creative Identity

Each project must define its own aesthetics. Never assume or propagate defaults from past productions:

| Dimension | ❌ Do NOT Hardcode | ✅ Project-Specific Determination |
| :--- | :--- | :--- |
| **Characters & Cast** | Alex, Stranger, or Zero Dollar City models | Audit project character bibles, SVGs, 3D meshes, or rigs per project. |
| **Visual World** | Underground bunkers, blast doors, surveillance grids | Establish project-specific environments (sunny nature, clean UI, parchment, space, etc.). |
| **Color Palette** | Dark midnight blue (`#0F172A`) or neon cyber tones | Pick palette based on genre (editorial earth tones, pastels, high-key corporate, etc.). |
| **Voice & Speech** | Andrew / Brian / Guy Edge-TTS narrator personas | Select narrator profiles, multilingual voices, or real audio stems per script. |
| **Music & Sound** | Pizzicato slapstick comedy or suspense sub-drops | Curate music genre (cinematic orchestral, lo-fi, synthwave, ambient) to fit the mood. |
| **Aspect Ratio** | 9:16 vertical only | Support 9:16 (Shorts/Reels), 16:9 (YouTube/Landscape), 1:1 (Square), or 4:5. |
| **Ending CTA** | A single repetitive channel sign-off | Adapt CTA to project context (Subscribe/Follow, Website Visit, Demo Trial, or Narrative Cliffhanger). |

---

## 5. Reusable Infrastructure vs. Project Implementations

To keep the codebase maintainable while preserving creative freedom, separate **generic infrastructure** from **project-specific creative implementations**:

### 🛠️ Shared Reusable Infrastructure (`shared/` or `packages/`):
* **Math & Easing Helpers:** Velocity-matched bezier curves, spring damping presets, unit conversions.
* **Caption Engine:** Robust `.srt` / `.json` word-level highlighter, pill container, and wrap calculation.
* **Audio Mixing Utilities:** Sidechain ducking calculators, multi-track gain balancers, broadcast loudness clamps.
* **Generic CTA Modules:** Parameterized Subscribe, Follow, and Notification bell button morph components (customizable colors, fonts, and timing).
* **Render & Verification Tools:** Automated frame checkers, aspect ratio validators, and contact-sheet generators.

### 🎨 Project-Specific Implementations (`projects/<project-name>/`):
* Character geometry, SVGs, sprites, and animation state machines.
* Narrative scene layouts, timelines, and camera sequences.
* Storyboards, episode scripts, and localized subtitles.
* Specific musical compositions and diegetic Foley sound cues.
* Episode production notes and review logs.

---

## 6. Adaptive 9-Step Creative Workflow

When initiating or contributing to any video project, follow this structured execution pipeline:

```mermaid
flowchart TD
    S1["1. Analyze Project Direction & Constraints"] --> S2["2. Inspect Assets, Models, Audio & Fonts"]
    S2 --> S3["3. Identify Relevant Remotion Skills"]
    S3 --> S4["4. Evaluate Reusable Utilities"]
    S4 --> S5["5. Design Composition & Track Hierarchy"]
    S5 --> S6["6. Implement Remotion React Markup"]
    S6 --> S7["7. Launch Studio & Interactively Preview"]
    S7 --> S8["8. Multi-Stage Quality Audit"]
    S8 --> S9["9. Export Approved Video & Stems"]
```

1. **Analyze Project Direction:** Determine genre, target platform, duration, resolution (e.g. 1080×1920 or 1920×1080), and FPS (typically 30 or 60).
2. **Inspect Assets:** Audit all provided art assets, vector files, 3D assets, voiceover tracks, and sound libraries.
3. **Identify Remotion Skills:** Consult the relevant skills (e.g., `remotion-captions` for subtitle-heavy projects, `remotion-maps` for travel history, `remotion-markup` for kinetic UI).
4. **Evaluate Reusable Utilities:** Reuse generic UI cards, spring curves, or CTA components without enforcing fixed styling.
5. **Design Composition Hierarchy:** Map out tracks, `<Sequence>` cut points, and independent sub-components before authoring JSX.
6. **Implement Markup:** Build clean components using `useCurrentFrame()`, `interpolate()`, and inline styling as prescribed by `remotion-markup`.
7. **Interactive Studio Preview:** Open Studio (`npx remotion studio`) and test timeline scrub, timing offsets, and responsive layout.
8. **Multi-Stage Quality Audit:**
   - **Visual:** Verify zero unintended black screens or frame pops at cut boundaries.
   - **Audio:** Verify clean stem separation, loudness standards (-14.0 LUFS master), and zero digital clipping.
   - **Subtitles:** Ensure word synchronization matches voice audio frame-by-frame.
9. **Export Approved Deliverables:** Render output to designated production folders only upon explicit instruction.

---

## 7. Project Isolation Protocol

To ensure stability across a multi-series workspace:

1. **Independent Sub-Directories:** Every creative project must reside in its own folder (e.g., `projects/<project-name>/` or `packages/<project-name>/`).
2. **Self-Contained Configs:** Compositions, package configurations, entry points, and static files must remain self-contained.
3. **No Cross-Project Asset Contamination:** Project A must not load media files directly from Project B's internal directories. Shared assets belong in a top-level `assets/` library.
4. **Zero Dollar City Pipeline Preservation:** The existing Zero Dollar City production pipeline (Three.js WebGL engine + `capture.mjs`) is an established, working workflow. It must not be altered, deprecated, or forcibly migrated into Remotion without explicit approval.

---

## 8. Remotion Studio & Rendering Quick Reference

### Launching Remotion Studio:
```bash
# Standard browser launch
npx remotion studio

# For non-interactive or automated environments
npx remotion studio --no-open --port=3000
```

### Rendering Video & Still Frames:
```bash
# Render full composition to video
npx remotion render <CompositionId> out/video.mp4

# Render specific still frame
npx remotion still <CompositionId> out/thumbnail.png --frame=45

# Render image sequence for review
npx remotion render <CompositionId> out/frames/ --frames=0,30,60,90
```

### Standard Output Locations (Per Project Rule):
* **Rendered Videos (.mp4):** `Output/videos/`
* **Audio Stems, SRT & Documentation:** `Output/doc/`
* **Cover Pages & Thumbnails:** `Output/cover pages/`

