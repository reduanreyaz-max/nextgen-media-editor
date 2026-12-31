---
name: velocity-edit
description: Velocity edit — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: Velocity edit

**Hook / structure:** Rubber-band speed: slow-fast-slow on every beat

## Recipe
Mark beat hits. Curve: 0.4x hold -> 2-4x snap -> 0.5x land. Zoom punch at slow moments, motion blur only while fast, flash/shake on hits. Patterns: reveal, hype, dramatic, pulse.

## Tools / implementation
FFmpeg split at beats, setpts per segment (0.5x=setpts=2*PTS), crop zoom, avgblur smear, concat.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Needs hard beat hits; mushy audio = weak velocity. Frame interpolation for smooth slow-mo.
