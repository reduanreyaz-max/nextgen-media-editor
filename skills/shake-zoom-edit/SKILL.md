---
name: shake-zoom-edit
description: Shake + zoom edit — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: Shake + zoom edit

**Hook / structure:** Impact shake and punch zoom on bass hits

## Recipe
Shake 2-4 frames only on hits (amp 6-14px at 720p), alternating zoom 1.0/1.15/1.3, rotation +-1.5deg, settle to still. Never shake whole video.

## Tools / implementation
FFmpeg crop with sin/cos offsets enable=between(t,hit,hit+0.12), scale back; zoompan/crop zoom.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Over-shake = unwatchable; keep face in frame, test frames.
