# Illustrated Storytelling — Editorial 2D Animation Style
**Ai.duniya Reusable Visual Style & Production Engine**

A modern editorial 2D animated storytelling preset for Instagram Reels, YouTube Shorts, and educational/moral narratives. Built around warm paper-textured canvas backgrounds, clean vector-proportioned characters, expressive facial acting, contextual backgrounds, and 3-stem scene-aware audio.

---

## 1. Visual Identity & Palette

### Core Aesthetic
- **Medium**: Flat 2D editorial illustration with clean vector styling.
- **Canvas Ground**: Warm off-white / beige paper background with subtle natural grain texture (`#F8F5EE`, `#FDFBF7`, `#E8DFD0`).
- **Character Proportions**: Natural, adult / youth editorial proportions (not childish bobbleheads, not hyper-realistic 3D, not abstract stickmen).
- **Line & Shading**: Crisp ink outlines (`#1E1B2E`) with soft flat tonal fills and subtle paper drop-shadows.
- **Composition**: Clean negative space, clear visual hierarchy, mobile-first framing (9:16 vertical 1080×1920).

### Preferred Colour Palette
| Tone | Hex Code | Usage |
| :--- | :--- | :--- |
| **Warm Paper Ground** | `#F8F5EE` / `#FDFBF7` | Base canvas background, warm ambient paper feel |
| **Beige / Sand** | `#E8DFD0` / `#D4C7B0` | Floors, secondary planes, desk tops, paths |
| **Muted Teal** | `#2A7B88` / `#38939B` | Suits, character shirts, architectural trim |
| **Sage Green** | `#6B8E7D` / `#8AA89B` | Indoor foliage, trees, sweaters, nature accents |
| **Muted Blue** | `#3B5B82` / `#4E739E` | Corporate shirts, trousers, evening skies |
| **Warm Brown** | `#6E4A35` / `#523624` | Hair, wooden furniture, desks, doors |
| **Burgundy** | `#802B38` / `#9E3A49` | Title cards, jackets, books, accent emphasis |
| **Golden Yellow** | `#E8A938` / `#F5BF4F` | Keyword highlights, warm lamps, sun, alert badges |
| **Ink Black** | `#1E1B2E` | Character outlines, text, sharp contrast details |

### Strictly Avoid
- Pure pitch-black voids or murky dark scenes.
- Random neon saturated colors (e.g. electric magenta/cyan).
- Uncanny valley realistic 3D human models.
- Generic AI-generated chaotic imagery with distorted limbs.
- Over-animated fidgeting where every object moves constantly.

---

## 2. Character Consistency System

Every character in an Illustrated Storytelling video is defined as a persistent configuration before scene authoring:

```javascript
const CHARACTER_CONFIG = {
  name: 'Arjun',
  gender: 'male',
  proportions: { headR: 38, neckH: 18, torsoW: 88, torsoH: 140, limbW: 20 },
  skin: '#E2A782',
  hair: { style: 'neat_side_part', color: '#2B231D' },
  face: { eyeColor: '#1E1B2E', browShape: 'gentle', nose: 'straight' },
  outfit: {
    shirt: '#3B5B82',     // Muted blue button-down
    collar: '#FFFFFF',
    pants: '#2B2E3D',     // Dark charcoal trousers
    shoes: '#4A3525',     // Brown oxfords
    accessories: ['watch', 'minimal_glasses']
  }
};
```

### Parametric Actor Methods
Characters respond to frame-by-frame posing via:
- `character.pose({ head: [tiltDeg, turnDeg], spine: [leanDeg], armL: [sh, el], armR: [sh, el], legL, legR, blink, gaze: [x, y], mood: 'smile'|'thoughtful'|'worried'|'neutral' })`
- Automatic natural eye blink cycle (blinks every 3.5s for 0.15s).
- Gaze tracking: eyes look at props, colleagues, or camera.
- Subtle breathing: torso expands by 1.5% periodically.

---

## 3. Background & Environment System

Contextual environments built with modular layers (back wall/sky, mid furniture/props, foreground accents):
1. **Office Environment**:
   - Clean modern desks, ergonomic mesh chairs.
   - Monitors with subtle UI graphs/cards.
   - Large paned window with soft daylight and city skyline silhouette.
   - Indoor potted plants (Monstera, Fiddle-leaf fig).
   - Ceramic coffee mugs with subtle steam wisps.
2. **Village / Rural Environment**:
   - Clay tile cottage roofs (`#B5553C`).
   - Winding stone/earthen roads.
   - Big shady banyan or neem tree with leafy canopy.
   - Wooden fences and terracotta pots.
3. **Interior / Home Environment**:
   - Warm cream plaster walls with framed art.
   - Wooden bookshelves with colorful bound books.
   - Warm standing floor lamps casting golden pools of light.
   - Cozy armchairs and side tables.
4. **Urban / Street Environment**:
   - Pavement walkway, brick textures, cafe awnings, streetlamps.

---

## 4. Typography & Subtitle Doctrine

### Subtitles (Bottom Zone: `y = 1580`)
- **Container**: Dark rounded rectangle (`rgba(15,20,30,0.88)` with `radius = 24px`, padding `18px 36px`).
- **Typography**: Inter / DM Sans (Weight 800/900), size `56px`, crisp white.
- **Trigger Words**: The most impactful verb or noun in each chunk is highlighted in **Golden Yellow** (`#FBBF24`).
- **Pacing**: Maximum 2 lines, chunked into 2–4 words per beat, synced accurately to audio boundaries.

### Title Cards & Editorial Pills (Top Zone: `y = 140 – 220`)
- **Pill Badges**: Rounded badge (`size = 48px`, background `rgba(15,20,30,0.85)`, accent text color).
- **Hero Title Cards**: Burgundy (`#802B38`) or Warm Cream card with elegant serif typography (`Fraunces` or `Caladea`).

---

## 5. 3-Stem Scene-Aware Audio Architecture

Every video exports 3 isolated stems in `Output/doc/`:
1. **Narration Track (`english_voiceover.wav` / `hindi_voiceover.wav`)**:
   - Warm, natural human prosody with conversational cadence.
   - No robotic pauses or unnatural synthetic pitch drops.
2. **Environmental Ambience (`environmental_ambience.wav`)**:
   - Scene-specific atmosphere: room tone, keyboard clicks, office murmurs, birds, wind in trees.
3. **Background Music & Foley SFX (`background_music.wav` & `sound_effects.wav`)**:
   - Thematic acoustic guitar, gentle piano, and warm strings.
   - Synchronized Foley for every physical action (paper rustle, door click, cup tap, footsteps).
   - Automatic sidechain ducking (-6 dB to -8 dB) during spoken narration.

---

## 6. Five-Stage Quality Control Protocol

Before approving any export:
1. **Story Review**: Strong 3-second hook, clear conflict, continuous visual progression, satisfying conclusion.
2. **Visual Review**: Character consistency across shots, zero dark muddy voids, balanced 9:16 vertical composition.
3. **Voice Review**: Natural conversational delivery, correct pronunciation, emotion matching scene beats.
4. **Audio Review**: Clear dialogue, ducked background music, realistic environmental ambience, synchronized SFX.
5. **Editing Review**: Subtitles aligned to spoken words, smooth camera zooms/pans, zero clipping.

