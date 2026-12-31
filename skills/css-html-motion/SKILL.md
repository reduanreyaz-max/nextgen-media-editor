---
name: css-html-motion
description: CSS / HTML motion graphics (HyperFrames) — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: CSS / HTML motion graphics (HyperFrames)

**Hook / structure:** Web-tech video: HTML/CSS/GSAP scenes rendered to MP4

## Recipe
Design scenes as HTML: kinetic type, logo reveal, product UI, charts, lower-thirds. GSAP timelines synced to beat markers, 9:16 safe zones, render via HyperFrames/Remotion, composite over footage with FFmpeg.

## Tools / implementation
HyperFrames (Apache-2.0) / Remotion (license: free small teams). CSS transforms, clip-path wipes, gradient text, particle canvas.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Keep text readable on phone; no copyrighted fonts/assets; render CPU cost.

## ⚡ Snappy timing (mandatory)
Entrances 0.15–0.30s easeOutBack/spring overshoot, start ON word/beat onset (<100ms), stagger 30–60ms, no slow fades, hold still after landing. See `skills/snappy-motion/SKILL.md`.
