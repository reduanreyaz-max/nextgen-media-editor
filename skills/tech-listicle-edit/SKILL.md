---
name: tech-listicle-edit
description: Tech listicle / "secret code" tutorial motion-graphics edit — numbered tips Shorts recipe. Use with root SKILL.md.
---

# Skill: Tech listicle edit (secret-code tutorial)

**Reference measured 2026-12-31:** Tanvir 360, "ChatGPT দিয়ে ১ সেকেন্ডে
ছবি এডিট! ৫টা Secret Code" (YouTube Short, 56s, 9:16, ~136K views).
Bengali tech-tips format; same recipe works in any language.

**Hook / structure:**
1. 0–8s hook: result cards fly in, kinetic text builds word-by-word,
   bold claim ("no app needed, just one small code").
2. Menu card: "এমন ৫টা Secret" + numbered list pills — promise + open loop.
3. N numbered segments (~9s each): header pill "নম্বর ১" + code/keyword
   pill, mock app UI typing the keyword, before/after cards side-by-side
   with arrow, one caption line.
4. CTA end: "আরও পেতে subscribe করো" + avatar + Subscribe→Subscribed
   button animation.

## Recipe
- Background: very dark (near-black tinted, e.g. dark red) + faint grid +
  vignette + floating dust. Measured mean YAVG ~42 — dark by design so
  UI cards and text pop; subject/result cards stay bright (dark edges,
  bright subject — same brightness lesson as montage edits).
- Accent color: one neon accent (red) for numbers, pills, keyword
  highlight inside captions; white bold text otherwise.
- No hard cuts: continuous motion graphics — slide/scale/fade, card pop
  with slight overshoot, blur dissolve between segments, light sweep on
  the result card.
- Captions: big bold kinetic text bottom-third, reveal word-by-word
  synced to voiceover phrases (not music beat); keyword in accent color.
- Progress dots under cards; header pill stays fixed per segment.

## Tools / implementation
HyperFrames/HTML motion (cards, pills, grid bg, kinetic text) or FFmpeg
drawtext + overlay cards. Word timing from TTS timestamps or Whisper.
Mock UI card = rounded-rect + typing animation. Before/after = two image
cards + arrow + labels. Easiest viral format to automate: no face
tracking, no beat grid; needs script + voice/TTS + images only.

## Universal rules
- Sync captions to voice phrases; beat-sync rule is for music edits.
- Subject/result cards bright against dark bg; text readable on phone.
- Self-check frame sheet vs reference, iterate 2–3 renders, send only final.
- Own/generated/royalty-free audio only; never copy reference music,
  footage, fonts, watermark, or channel branding.

## Limits / copyright / honesty
"Secret codes" (/proshot, /newbg…) are prompt tricks, not real app
commands — never promise they work literally; present as prompt ideas.
Keep claims truthful; demo results must be real outputs.

## ⚡ Snappy timing (mandatory)
Entrances 0.15–0.30s easeOutBack/spring overshoot, start ON word/beat onset (<100ms), stagger 30–60ms, no slow fades, hold still after landing. See `skills/snappy-motion/SKILL.md`.
