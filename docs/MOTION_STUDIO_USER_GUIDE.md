# Motion Studio User Guide (Bang Motion Engine)

## Overview

**Motion Studio** is a first-class, lightweight, and deterministic Motion Graphics Engine embedded inside **AI Video Studio** (`E:\Shubhang\ANTIGRAVITY AI VIDEOS`). Powered by the open-source **Bang Motion** architecture (v1.19.0, MIT License, by Bang Tutorial), it enables AI agents, creators, and developers to generate broadcast-quality web motion graphics, kinetic typography, explainers, product promos, and SaaS showcases using standard HTML5, CSS3, SVG, Canvas, and GSAP.

---

## Key Capabilities & Philosophy

1. **Deterministic Timeline Contract (`window.OPENER`)**:
   - Every motion composition exposes a deterministic API: `window.OPENER = { W, H, DURATION, tl, seek(t), seekFrame(t), ready }`.
   - Time is driven by math, not screen recordings. Zero dropped frames, zero stutter.
2. **Streaming Frame Capture (Zero-Disk-Thrashing)**:
   - High-speed headless Chrome DevTools Protocol (CDP) pipe streaming directly into FFmpeg `stdin` (`-f image2pipe`).
   - Eliminates thousands of intermediate PNG files on disk, saving SSD life and preventing RAM spikes on low-spec hardware (Intel Core i3 / 8 GB RAM).
3. **Draft Mode Scalability**:
   - Supports `--draft` / `--scale=0.5` generating 960×540 previews in seconds.
   - Master exports render full 1080p (1920×1080) at 30 or 60 FPS.
4. **Remotion & Hybrid Pipeline Interoperability**:
   - Remotion bridge components (`MotionVideoLayer` and `MotionIframeBridge`) allow effortless compositing in Remotion Studio.
5. **Strict Project Organization (AGENTS.md Policy)**:
   - Rendered videos (`.mp4`) output to `Output/videos/`.
   - Audio stems, documentation, and subtitles output to `Output/doc/`.
   - Snapshots and thumbnails output to `Output/cover pages/`.

---

## 7 Core Motion Graphic Categories

| Category | Template ID | Description | Default Duration |
| :--- | :--- | :--- | :--- |
| **Motion Opener** | `motion-opener` | 3D camera travel, glowing gradient shapes, living background, persistent typography. | 15.0s |
| **Kinetic Typography** | `kinetic-typography` | High-velocity poster color-block slam, block wipe, stamp, rhythmic word reveals. | 12.0s |
| **Product Promo** | `product-promo` | Flat pop product showcase with floating UI cards, badges, and spring overshoots. | 15.0s |
| **Animated Explainer**| `animated-explainer` | Continuous-action parallax terrain, high-speed train hero, metric callouts. | 20.0s |
| **SaaS Showcase** | `saas-showcase` | B2B glassmorphic dashboard assembly, animated cursor click, motivated zoom-in. | 15.0s |
| **Brand Reveal** | `brand-reveal` | Geometric vector emblem draw-on, metallic specular light sweep, radial leak flare. | 8.0s |
| **Custom Scene** | `custom-scene` | Flexible boilerplate for raw DOM, SVG, Canvas, and Three.js motion sequences. | 10.0s |

---

## Command Line Interface (CLI)

The CLI is located at `motion-engine/cli.js`:

```bash
# 1. List all available templates
node motion-engine/cli.js list-templates

# 2. List design presets (10 styles, 19 opener concepts, 6 explainer styles)
node motion-engine/cli.js list-presets

# 3. Create a new project from a template
node motion-engine/cli.js create my-promo --template=promo

# 4. Create with custom parameters (JSON override)
node motion-engine/cli.js create my-saas --template=saas --params='{"brandName":"VortexAI","headerTitle":"Autonomous Operations"}'

# 5. Interactive Browser Preview with scrub bar
node motion-engine/cli.js preview projects/my-promo/index.html

# 6. Capture Keyframe Snapshots (auto-saved to Output/cover pages)
node motion-engine/cli.js snap projects/my-promo/index.html --times=1.0,3.5,7.0

# 7. Render Master Video (auto-saved to Output/videos)
node motion-engine/cli.js render projects/my-promo/index.html --output=my_promo_master.mp4 --fps=30

# 8. Render Fast Draft (0.5x scale, ultrafast)
node motion-engine/cli.js render projects/my-promo/index.html --output=my_promo_draft.mp4 --draft
```

---

## Python Adapter API

For AI agents and automated scripts, `motion-engine/adapter.py` provides clean Python bindings:

```python
from motion_engine.adapter import (
    list_templates,
    get_presets,
    create_project,
    render_video,
    capture_snapshots
)

# List templates
templates = list_templates()

# Scaffold a project
project = create_project(
    project_name="cyber-launch",
    template_id="brand-reveal",
    parameters={
        "brandName": "CYBERPULSE",
        "slogan": "THE FUTURE OF SYNTHESIS"
    }
)

# Capture snapshot cards
snapshots_dir = capture_snapshots(
    html_path=project["indexPath"],
    timestamps=[1.0, 3.5, 7.0]
)

# Render master MP4 video
video_path = render_video(
    html_path=project["indexPath"],
    output_filename="cyber_launch_master.mp4",
    fps=30,
    scale=1.0
)
```

---

## Remotion Interoperability Bridge

Use `motion-engine/remotion/MotionBridge.tsx` inside any Remotion project:

```tsx
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { MotionVideoLayer, MotionIframeBridge } from '../../motion-engine/remotion';

export const MyMainComposition = () => {
  return (
    <AbsoluteFill>
      {/* Background Track */}
      <div style={{ backgroundColor: '#0A0E1A', width: '100%', height: '100%' }} />

      {/* Layer 1: Pre-rendered Motion Studio Graphic */}
      <MotionVideoLayer
        src={require('../../../Output/videos/motion_studio_test_render.mp4')}
        startFrame={0}
        volume={1}
      />

      {/* Layer 2: Live HTML Motion Studio Bridge (optional) */}
      {/* <MotionIframeBridge htmlUrl="http://localhost:5178/index.html?clean=1" /> */}
    </AbsoluteFill>
  );
};
```

---

## Hardware Optimization Guidelines (Intel Core i3 / 8 GB RAM)

1. **Use `--draft` during iteration**: Drafting at 0.5x scale (960×540) uses only 25% of the pixel fill rate and completes 4x faster with minimal RAM overhead.
2. **Visual Verification with Snapshots**: Always capture 2–4 keyframe snapshots (`node cli.js snap ...`) to inspect typography, layout, and color before initiating a full video render.
3. **Direct Memory Piping**: The native CDP `capture.mjs` implementation pipes JPEG frames directly from Chrome memory to FFmpeg `stdin`. Do not use old Puppeteer scripts that write loose PNG files to the hard drive.
4. **Offline Resilience**: Essential scripts like GSAP are vendored locally in `motion-engine/vendor/gsap.min.js`, ensuring renders never fail due to network hiccups.

