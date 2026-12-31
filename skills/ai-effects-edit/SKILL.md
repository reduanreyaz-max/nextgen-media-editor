---
name: ai-effects-edit
description: AI effects edit — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: AI effects edit

**Hook / structure:** AI bg remove, upscale, slow-mo interpolation, style transfer, text-to-video inserts

## Recipe
Use AI only where it adds: rembg cutout glow, Real-ESRGAN upscale, RIFE/minterpolate slow-mo, background replace, AI B-roll inserts labeled. Keep face natural.

## Tools / implementation
rembg, Real-ESRGAN, RIFE (GPU), FFmpeg minterpolate; API video models optional paid.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
GPU/API cost, artifacts on faces/hands, disclose AI-generated content where platform requires.
