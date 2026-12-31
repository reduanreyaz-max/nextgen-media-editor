---
name: logo-animation
description: Logo animation — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: Logo animation

**Hook / structure:** Reveal in 1.5-3s: draw-on, glitch, shine, particle assemble

## Recipe
Start dark/blur, reveal with mask wipe or scale snap on beat, shine sweep, settle with tagline, hold 0.5s. Transparent or brand-color background versions.

## Tools / implementation
HyperFrames SVG/CSS mask + GSAP; FFmpeg alpha overlay, alphamerge.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Only animate logos user owns/has rights to.
