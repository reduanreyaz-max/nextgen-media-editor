---
name: podcast-clip
description: Podcast clip — viral short-form editing recipe. Use with root SKILL.md style-copy pipeline.
---

# Skill: Podcast clip

**Hook / structure:** Strong statement hook, speaker close-up, karaoke captions

## Recipe
Find hook line, silence-cut, face-track crop, word-highlight captions, punch zoom on emphasis, B-roll cutaway, end on question/CTA.

## Tools / implementation
faster-whisper/WhisperX word timing, ASS karaoke, auto-editor silence cut, FFmpeg crop zoom.

## Universal rules
- Measure reference brightness/saturation/warmth; brightness floor (never far below reference).
- Face/subject fully in frame, centered, headroom; cuts on beat; peak moment = slow-mo + punch zoom.
- Self-check frame sheet vs reference, iterate 2-3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music, footage, fonts, watermark.

## Limits / copyright
Bengali ASR errors: LLM correction pass; speaker consent.
