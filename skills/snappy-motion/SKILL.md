---
name: snappy-motion
description: Snappy "thas-thas" motion timing — instant word/beat-synced entrances like viral motion-graphics edits. Use for ALL animated text, cards, captions, logos, UI scenes. Slow fades are the #1 reason an edit feels amateur.
---

# ⚡ Skill: Snappy Motion (ঠাস-ঠাস মোশন)

**Owner complaint that created this skill (2027-01-01):** "Reference
videos are beautiful, motion comes instantly with the words — thas
thas. Mine comes late, one motion after another slowly."
Root cause: entrances were 0.5–1.0s linear/ease-in fades starting
*after* the word. Viral edits do the opposite: short, overshooting,
starting *on* the word/beat.

## Measured reference (2027-01-01)

YouTube tutorial intro with Muse-made motion-graphics demo
(youtu.be/mQLn_6alX3E, first 32s, frame-diff analysis @30fps):
motion bursts mostly **0.07–0.33s** long (0.57, 0.80–0.90,
1.23–1.57, 1.83–1.97, 3.00–3.17, 6.23–6.53, 9.23–9.57s…),
new element every ~0.5–1.5s, cards/numbers/stamps pop in fully
within ~7 frames, then hold still while voice continues.
Motion is *bursty*: fast in, dead still, fast in. Never continuous
slow drift.

## The rules (apply to every animated element)

1. **Entrance duration 0.15–0.30s.** Text pop 0.18s, card 0.25s,
   big title 0.30s max. Anything ≥0.5s feels late. Exits even
   faster: 0.10–0.15s, or hard cut.
2. **Easing: easeOutBack / spring overshoot, never linear/ease-in.**
   Scale 0.90 → 1.05 → 1.00 (overshoot ~5%), or translate with
   overshoot. easeOutBack: `1 + 2.7*(t-1)^3 + 1.7*(t-1)^2`.
   GSAP: `ease: "back.out(1.7)"`, spring: stiffness 260, damping 20.
   CSS: `cubic-bezier(.34,1.56,.64,1)`.
3. **Start ON the word/beat onset, offset < 100ms** (target <50ms,
   ~1 frame @30fps). Get word timestamps (WhisperX/forced align)
   or beat grid (beat-sync skill); element animation `t0` = word
   onset. Starting even 200ms after the word reads as "late".
   Pre-roll: begin scale at 0.9 exactly on onset so peak (1.05)
   lands ~120ms later, reinforcing the spoken stress.
4. **Stagger 30–60ms** between siblings (words, list items, cards).
   100ms+ stagger = slow cascade. Whole group done within 0.4s.
5. **No slow fades.** Opacity 0→1 in ≤0.10s combined with scale/
   translate pop. A pure fade is allowed only for background
   cross-dissolve ≤0.2s. Never fade text in over 0.5s+.
6. **Hold still after landing.** No idle floating/drifting on text
   or cards (tiny ≤2px breathing on hero logo only). Stillness
   between bursts is what makes the next pop feel instant.
7. **One motion per spoken idea.** New card/number/keyword pops on
   its word; don't animate decoration between words. Caption
   keyword highlight switches on the word, scale pulse 1.0→1.08→1.0
   in 0.15s.
8. **Cut pace:** scene/shot change every 1.5–3s in talking motion
   graphics, hard cut or 0.1s whip/zoom-blur — never 0.5s dissolve.
   Punch-zoom on emphasis word: 1.0→1.12 in 0.12s easeOut.
9. **Numbers count fast:** counter roll 0.4–0.6s easeOutExpo,
   landing with a scale pop + stamp (e.g. "FREE", "লাগবে না!").
10. **Sound sells snap:** whoosh/pop SFX ≤0.15s starting 20–30ms
    *before* visual peak. No SFX = motion feels slower than it is.

## Before → After (our old defaults, fixed)

| Element | ❌ Before | ✅ Snappy |
|---|---|---|
| Text entrance | 0.8s linear fade | 0.18s easeOutBack pop |
| Card entrance | 0.6s ease-in slide | 0.25s back.out(1.7), overshoot |
| List stagger | 150ms | 40ms |
| Caption switch | after word (~250ms late) | on word onset (<50ms) |
| Scene transition | 0.5s dissolve | hard cut / 0.1s zoom-blur |
| Exit | 0.4s fade | 0.12s scale-down or cut |

## Implementation notes

- **HyperFrames/GSAP:** default `duration: 0.22, ease: "back.out(1.7)"`;
  timeline positions from word timestamps, not round seconds.
- **Remotion:** `spring({fps, frame, config:{stiffness:260,damping:20}})`,
  interpolate scale [0.9,1.05,1] — never `interpolate` linear fade 15+ frames.
- **FFmpeg drawtext/overlay:** alpha ramp ≤3 frames; scale pop via
  `scale=w='iw*(0.9+0.15*ease)'` per-frame expression with easeOutBack.
- **Self-check:** frame-diff the render; motion bursts should be
  0.07–0.35s with still holds between. If diff stays >threshold
  continuously for >0.5s, motion is too slow — shorten it.
  Verify pop start vs word onset offset <100ms.

## Limits / copyright

Timing/style only — never copy reference footage, music, fonts,
or exact layouts. Snappy timing does not fix weak script/voice;
word-sync needs decent word timestamps (Bangla ASR errors shift
onsets — spot-check keywords manually).
