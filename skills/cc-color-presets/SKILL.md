---
name: cc-color-presets
description: CC / color correction presets — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: CC / color correction presets

**Hook / structure:** One-tap looks: bright vivid, moody, sepia, teal-orange, B&W velocity, subject-pop

## Recipe
Measure reference YAVG/saturation/warmth first. Luminance histogram LUT, S-curve, lifted shadows, brightness floor within +-15% of reference, skin check. Presets are starting points, always match measured reference.

## Tools / implementation
FFmpeg lut3d, curves, eq, colorbalance, hue, vignette, noise. See root SKILL.md grading mistake log.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Too-dark grade is #1 failure; per-channel LUT kills skin/saturation.
