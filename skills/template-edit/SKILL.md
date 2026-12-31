---
name: template-edit
description: Template edit (CapCut-style) — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: Template edit (CapCut-style)

**Hook / structure:** Pre-built timing/effects, user drops clips in slots

## Recipe
Template = beat markers + slot durations + transitions + text slots + grade. Detect beats, fill slots with best close-up segments, auto-crop face-track, export. Remix templates: fast cuts, zooms, beat drops.

## Tools / implementation
FFmpeg concat/xfade chain, drawtext slots; HyperFrames for animated slots. Store template as JSON StyleSpec.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Never copy CapCut proprietary templates/assets; build own timing/effects.
