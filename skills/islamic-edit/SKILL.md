---
name: islamic-edit
description: Islamic edit — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: Islamic edit

**Hook / structure:** Quran/hadith quote card, calm nature bg, elegant Arabic+Bengali type

## Recipe
Respectful pacing, soft fade, gold/white type on dark or nature background, recitation audio ducking, source citation on screen, no music if user prefers nasheed/voice only. Islamic greeting.

## Tools / implementation
HyperFrames text cards, FFmpeg fade/eq; Arabic font shaping check (HarfBuzz).

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Verify quote/source accuracy; never fabricate hadith; respect recitation copyright.
