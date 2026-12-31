---
name: anime-edit
description: Anime edit / AMV — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: Anime edit / AMV

**Hook / structure:** Impact frame hook, character close-up, beat-synced action, loop

## Recipe
Select 8-16 shots, velocity ramps on hits, shake+flash on impacts, RGB split 2-4 frames, saturated grade, speed lines/glow overlay, 60fps export.

## Tools / implementation
FFmpeg setpts ramps, rgbashift, crop shake; HyperFrames glow/text. minterpolate for smooth slow-mo (CPU heavy).

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Anime footage/music copyrighted; fan-edit only with licensed/owned material, no episode re-upload.
