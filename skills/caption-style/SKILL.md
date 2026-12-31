---
name: caption-style
description: Caption style-copy — viral short-form editing recipe. Use with root SKILL.md.
---

# Skill: Caption style-copy

**Hook / structure:** Word-by-word karaoke, highlight color, readable on mute

## Recipe
faster-whisper/Groq transcript, WhisperX word timing, match reference font size/position/color via frame analysis, burn-in, Bengali correction pass, safe zones above platform UI.

## Tools / implementation
ASS subtitles, FFmpeg drawtext/subtitles, HyperFrames.

## Universal rules
- Brightness floor, subject fully in frame, cuts on beat, self-check iterate 2-3 renders, final only.
- Own/royalty-free audio only; never copy reference music/footage/fonts.

## Limits / copyright
ASR errors especially Bengali names; show transcript before render.
