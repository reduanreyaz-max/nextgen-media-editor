---
name: kinetic-typography
description: Kinetic typography — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: Kinetic typography

**Hook / structure:** Words fly/scale/stamp on beat, one idea per screen

## Recipe
Split script into 1-4 word beats, alternate scale/position/color, highlight keyword, ease-out snap, hold final line. Bengali: Noto Sans Bengali Bold, check conjuncts.

## Tools / implementation
HyperFrames/GSAP or FFmpeg drawtext enable windows; ASS subtitles for karaoke.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Too fast = unreadable; max ~3 words/sec for body text.

## ⚡ Snappy timing (mandatory)
Entrances 0.15–0.30s easeOutBack/spring overshoot, start ON word/beat onset (<100ms), stagger 30–60ms, no slow fades, hold still after landing. See `skills/snappy-motion/SKILL.md`.
