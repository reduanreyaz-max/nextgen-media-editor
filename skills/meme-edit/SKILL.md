---
name: meme-edit
description: Meme edit — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: Meme edit

**Hook / structure:** Setup 0-2s, punchline freeze/zoom, caption stamp

## Recipe
Freeze frame + flash + label, record-scratch style stop, zoom face, big caption, loop. Headbop variant: cutout head snaps on kick, rotate +-6-10deg alternating.

## Tools / implementation
FFmpeg freeze (trim+loop frame), crop zoom, drawtext; rembg cutout for headbop.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Meme sources copyrighted; transformative short use, no re-upload farms.
