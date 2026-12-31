---
name: nextgen-media-editor
description: Reference-video style-copy video editing. Analyze a viral reference edit into a StyleSpec (cut pace, beat/BPM, color grade, brightness, framing), then render the user's normal footage in that style — 9:16 face-tracked crop, beat-synced cuts, slow-mo/speed ramps, peak-moment punch zoom, histogram-matched color grading with brightness floor, flash transitions, hook text, generated beat. Use whenever a user gives a reference video + normal video and wants the normal one edited "like" the reference, or asks for viral/football/montage/lyric style editing.
---

# 🎬 NextGen Media Editor — Reference Style-Copy Editing Skill

This skill teaches you everything learned the hard way building a
reference-style-copy editor, so you never repeat the mistakes. It was given
away free so nobody else goes through the same hardship. 💛

**The job:** user gives (1) a reference video whose edit style they love and
(2) a normal/raw video. You render the normal video *in the reference's
style*. Honest promise: **style-match (~65–85% closeness on pace, grade,
zoom, framing), never a photocopy.** Say this plainly before starting.

---

## 1. Golden rules (never break these)

0. **🥁 BEAT SYNC 100/100 — the #1 skill.** The video must match the
   song beat exactly: every cut, flash, zoom and shake lands on a beat,
   frame-accurate, verified mean offset < 30ms. Full recipe:
   `skills/beat-sync/SKILL.md`. Never `shot = target / nseg` — that
   division is what throws cuts off the grid (measured 83ms mean error).

0b. **⚡ SNAPPY MOTION — instant, on the word.** Every animated element
   enters in 0.15–0.30s with easeOutBack/spring overshoot, starting ON
   the word/beat onset (<100ms offset), stagger 30–60ms, no slow
   fades, hold still after landing. Slow 0.5–1s fades are why edits
   feel late/amateur. Full recipe: `skills/snappy-motion/SKILL.md`.

1. **Never copy copyrighted material.** Not the reference's music, footage,
   fonts, or watermark. Copy only style: tempo, cut pace, color, framing.
   Generate your own beat or use royalty-free music. Copying the song =
   copyright strike for the user.
2. **Self-check before sending.** Never send the first render. Extract
   frames, compare against the reference frame-by-frame (pace, grade,
   framing, zoom), fix, re-render. Iterate at least 2–3 times. Only the
   final output goes to the user — no intermediates.
3. **Brightness floor.** The #1 beginner failure is grading too dark.
   Measure the reference brightness and never render far below it (see §5).
4. **Face fully in frame, centered.** The #2 failure is the subject's face
   half cut off at the edge. Track the face; keep headroom (§4).
5. **Peak moment gets the full zoom.** The shot/goal/drop moment must punch
   in close with slow-mo. Missing it makes the whole edit feel flat (§6).
6. **Verify the output file** (exists, duration, resolution, has audio)
   before claiming done. Never fake completion.

---

## 2. Pipeline overview

```
reference.mp4 ──► analyze ──► StyleSpec (JSON)
normal.mp4 ─────► analyze ──► face track + motion track + peak time
StyleSpec + tracks ──► edit plan ──► FFmpeg render ──► self-check frames
        ▲                                                    │
        └──────────── fix & re-render (2–3×) ◄───────────────┘
```

Reference implementation: `nextgen_media_editor/style_copy.py` in this repo
(stdlib + numpy + Pillow + FFmpeg; OpenCV optional for face tracking).
Key functions: `analyze_reference(path) -> StyleSpec`,
`render_style_copy(ref, normal, out, title="", spec=None, max_dur=20)`.

---

## 3. Step 1 — Analyze the reference (build the StyleSpec)

Extract, do not guess:

- **Cut pace:** scene detection (FFmpeg `select='gt(scene,0.35)'`, retry at
  0.25 if <3 cuts). Record shot count and **median shot length**.
  Viral football edits: median shot ≈ 0.5–1.0s. Emotional intro + fast
  montage structure is common (slow first ~40%, then beat montage).
- **Beat/BPM:** onset analysis of the audio. Football edits often read
  double-time (~160–175 BPM detected = ~80–87 real). Quantize shot length
  to a beat multiple: `shot = max(beat, round(shot/beat)*beat)`.
- **Color:** sample ~8–14 frames; measure mean **brightness** (max-channel
  mean), **saturation**, **warmth** (R−B). Reference example (bright vivid
  Neymar edit): brightness YAVG ≈ 115, saturation ≈ 25 (FFmpeg signalstats
  scale) — bright, warm, lifted shadows, rich green pitch, glowing jersey.
  *Not* dark/moody. Always measure; styles differ.
- **Aspect:** vertical 9:16 is the default target.
- **Text:** crude caption guess from high-contrast rows in the bottom third;
  many viral edits have *no* captions, only a small watermark — then don't
  add captions, only an optional hook title.

StyleSpec fields: `duration, width, height, vertical, cuts, shot_count,
median_shot, bpm, saturation, brightness, warmth, text_guess`.

---

## 4. Step 2 — Analyze the normal video (framing)

- **Face track:** YuNet DNN (OpenCV Zoo `face_detection_yunet_2023mar.onnx`)
  sampled every 0.25s → largest face center/width, normalized. Fallback:
  motion/saliency centroid; last resort fixed center (0.5, 0.42).
- **Crop rule:** 9:16 crop centered on the face, face in the **upper
  third**, headroom above, face **fully** inside the frame. Smooth the
  crop path between segments — random drift looks amateur.
- **Close-up scoring:** prefer segments where the subject is large
  (skin-tone + detail score). Wide stadium shots kill the viral feel;
  the reference is mostly close-ups. This was iteration-1's failure:
  too many wide shots → fixed by close-up segment selection.
- **Motion track:** frame-difference energy per sample; used for peak
  detection and zoom target.

### Mistake log — framing
- ❌ Fixed center crop → face half out of frame, subject at the edge.
- ❌ Per-segment random crop → jittery drift.
- ✅ Face-tracked crop, smoothed, upper-third, headroom.

---

## 5. Step 3 — Color grading (the part everyone gets wrong)

Goal: match the reference's *measured* color, bright and vivid.

**What works:**
1. **Luminance histogram-matching LUT** (.cube, applied via FFmpeg `lut3d`):
   match the normal video's luminance histogram to the reference's.
2. **S-curve contrast** (gentle), **warm highlights / teal shadows**
   colorbalance, saturation lift toward the reference value.
3. **Lifted shadows** curve — viral edits have lifted, glowing shadows.
4. Light vignette + subtle film grain + very light glow (≤0.08 screen
   blend).
5. **Brightness floor:** after grading, measure output brightness; if it
   is far below the reference (e.g. reference YAVG 115, output 78 — a real
   failure we shipped once), lift exposure/shadows and re-render. Target
   output brightness within ~±15% of the reference.

**Mistake log — grading (all real, all shipped once):**
- ❌ Glow/screen-blend at 0.20 → colors washed out, "no grading at all"
  look. Fix: glow ≤ 0.08.
- ❌ Per-channel histogram LUT → skin went red, saturation died.
  Fix: **luminance-only** histogram matching.
- ❌ Shadow-crushing curve + brightness −0.015 + strong vignette →
  output YAVG 78 vs reference 115, "too dark". Fix: lifted-shadow curve,
  brightness floor from reference, gentler contrast/vignette.
  After fix: output YAVG 125, saturation 28.9 — close to reference.
- ❌ Pink/magenta cast from over-warmth. Fix: reduce warmth/glow, check
  skin tones in self-check frames.

---

## 6. Step 4 — Edit plan & render

- **Structure:** slow-mo opener (0.7×) → beat-synced montage → peak →
  celebration close-up. Chronological segment order from the normal video.
- **Shot length:** reference median shot, beat-quantized, clamped
  0.55–1.6s. Output ≤ 20s, 720×1280 (free) / 1080×1920 (premium).
- **Speed ramps:** 1.25× on approach, 0.5× (or 0.42×) slow-mo at impact.
- **Zoom punch-ins:** alternating zoom per cut; **peak segment zooms
  continuously 1.10× → ~2.15×** following the motion centroid toward
  player+goal, across ~3 segments (~2.1s): approach → slow-mo impact →
  ball in net. Then celebration face close-up.
- **Peak detection:** motion-energy peak inside a pitch-dominant wide shot
  (the shot moment), not just global max motion (crowd shots spike too).
- **Transitions:** white-flash frame on cuts (very common in viral edits);
  keep it short/strong like the reference.
- **Hook text:** big bold title, first seconds only, if the style uses it.
  Bengali text needs a Bengali font (e.g. Noto Sans Bengali Bold).
- **Audio:** synthesize a beat at the reference BPM (kick/hat pattern),
  low stadium/ambient audio underneath. **Never** the reference song.

### Mistake log — pacing/zoom
- ❌ Uniform shot lengths ignoring BPM → cuts feel off-beat, amateur.
- ❌ Peak moment at normal speed/wide → the best moment feels flat.
  Fix: peak = slow-mo + full punch zoom close-up.
- ❌ Zooming on a fixed center → subject leaves frame. Fix: zoom follows
  face/motion track.

---

## 7. Step 5 — Self-check & iterate (mandatory)

1. Extract a frame sheet (e.g. 12–24 frames) from the render + peak frames.
2. Compare with reference frames: face centered & whole? Brightness close
   to reference (measure YAVG)? Skin natural (not red/pink)? Peak zoom
   close on player+ball? Cuts on beat? Any wide empty shots?
3. Fix the worst issue, re-render. Repeat 2–3 times minimum.
4. Only then send the final. Report honest match estimate (e.g. 70–80%)
   and what is still missing (hand-made VFX, ball-specific tracking…).

Typical iteration arc: v1 too wide/washed → v2 pink cast/too dark →
v3 close-up, bright, natural skin, peak zoom. Expect this; budget for it.

---

## 8. Limits & honest expectations

- Style-match 65–85%; complex After Effects VFX/3D (25–45%) cannot be
  auto-copied. Say so before starting.
- Reference ≤ 90s, normal video ≤ 60s (free) / 180s (premium) are sane
  limits; render one job at a time (queue + progress messages) — rendering
  is CPU-heavy, 1 min of video can take minutes on a small server.
- Face tracking can pick a teammate's head in crowd frames; ball-specific
  tracking is roadmap, motion centroid is the current proxy.
- Bengali captions: Whisper works but with spelling errors — needs an
  LLM correction pass. Caption style-copy (karaoke) is roadmap.

## 9. Roadmap (build in this order)

1. Caption style copy (WhisperX word timing, karaoke highlight)
2. Transition library (whip pan, zoom blur, glitch, shake)
3. Ball/object tracking for peak zoom
4. Preview-before-approve (small preview → user OK → final render)
5. Motion-graphics templates: kinetic typography, lyric video, Islamic
   cards, gaming montage, product ad, wedding, podcast clips, logo anim
6. Topic → full video (script → stock → TTS → captions → render)

## 10. Install for any AI agent

- **Claude Code / Codex / similar:** copy this `SKILL.md` into the agent's
  skills directory (e.g. `~/.claude/skills/nextgen-media-editor/SKILL.md`)
  and clone this repo for the reference implementation.
- **Any other AI:** paste this file into its system prompt / knowledge.
  Everything needed is in this file; the Python pipeline in
  `nextgen_media_editor/style_copy.py` is the working reference.
- **Runtime deps:** Python 3.10+, FFmpeg, numpy, Pillow; optional OpenCV +
  YuNet ONNX model for face tracking. No API keys required for the core
  pipeline. Optional later: Gemini Vision (style reading), Pexels (stock),
  Groq Whisper (captions) — keys via secure storage, never in chat/code.

---

*Made with love, given away free. যেন আর কারো কষ্ট না হয়। 💛*

## 11. Reference library — six measured style families

Full table and rules: `skills/reference-library/REFERENCES.md`.
Per-type skills: `skills/football-montage/`, `skills/lyric-video/`,
`skills/caption-style/`, `skills/motion-graphics/`.

Families: bright vivid (YAVG 115.6, flash cuts), subject-pop loop
(98.4, morph blur, square), moody loop close-up (80.1, dissolves),
loop-repeat blur (84.3, motion smear), golden sepia (70.4, warm
vintage), glitch accent (RGB split, red streak peak). Detect the
family from measured brightness/saturation/warmth/cut pace/BPM and
match it — never one fixed grade. Brightness floor, face fully in
frame, peak punch-zoom slow-mo, loop-repeat final third, aspect as
style, own beat only. These were learned from real user feedback:
"color grading didn't happen, face is off-center, output is too
dark, zoom fully at the shot moment" — each became a rule above.


## 12. All viral edit skills (2026 library)

Every viral edit type has its own recipe file. Load the matching one
plus this root skill. "CSS editor" requests = cover BOTH
`cc-color-presets` (CC = color correction) and `css-html-motion`
(HTML/CSS/GSAP HyperFrames motion graphics).

- `skills/ai-effects-edit/SKILL.md`
- `skills/anime-edit/SKILL.md`
- `skills/before-after-edit/SKILL.md`
- `skills/birthday-edit/SKILL.md`
- `skills/caption-style/SKILL.md`
- `skills/cc-color-presets/SKILL.md`
- `skills/css-html-motion/SKILL.md`
- `skills/fan-edit/SKILL.md`
- `skills/football-montage/SKILL.md`
- `skills/gaming-edit/SKILL.md`
- `skills/headbop-edit/SKILL.md`
- `skills/islamic-edit/SKILL.md`
- `skills/kinetic-typography/SKILL.md`
- `skills/logo-animation/SKILL.md`
- `skills/loop-edit/SKILL.md`
- `skills/lyric-video/SKILL.md`
- `skills/meme-edit/SKILL.md`
- `skills/motion-graphics/SKILL.md`
- `skills/movie-clip-edit/SKILL.md`
- `skills/news-edit/SKILL.md`
- `skills/panel-montage/SKILL.md`
- `skills/phonk-edit/SKILL.md`
- `skills/podcast-clip/SKILL.md`
- `skills/product-ad/SKILL.md`
- `skills/real-estate-edit/SKILL.md`
- `skills/reference-library/SKILL.md`
- `skills/shake-zoom-edit/SKILL.md`
- `skills/snappy-motion/SKILL.md`
- `skills/tech-listicle-edit/SKILL.md` — secret-code/listicle tutorial
  motion graphics (measured ref: Tanvir 360 Short, 2026-12-31)
- `skills/template-edit/SKILL.md`
- `skills/tutorial-edit/SKILL.md`
- `skills/velocity-edit/SKILL.md`
- `skills/vlog-edit/SKILL.md`
- `skills/wedding-edit/SKILL.md`
- `skills/reference-library/REFERENCES.md` — six measured style families

2026 trend notes baked into recipes: velocity speed-ramps are the #1
engine (slow hold -> snap on bass hit), phonk edits, fan/AMV/movie
clip edits, CapCut-style beat templates, multi-panel beat montages,
headbop loops, word-highlight captions (most viewing is muted),
glitch/RGB-split transitions, loop-repeat endings. Trend formats
change weekly; the evergreen core is beat + velocity + grade +
framing + hook in first 2 seconds.
