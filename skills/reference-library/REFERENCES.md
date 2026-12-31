# Reference style library — measured learnings (2026-12-31)

Six real football edits were measured frame-by-frame. **Lesson zero: there
is no single "football edit look."** Detect the reference family from
measured brightness / saturation / warmth / cut pace / BPM, then match it.
Never force one fixed grade. Subject (face/jersey) stays bright in every
family; darkness lives at the edges (vignette), never over the subject.

| # | Family | Brightness YAVG | Saturation | Signature |
|---|--------|----------------|------------|-----------|
| 1 | Bright vivid (@owljr) | 115.6 | 25.0 | Slow emotional intro → fast beat montage, white flash cuts, lifted shadows, rich green pitch, saturated yellow |
| 2 | Subject-pop loop (@phanx.ae) | 98.4 | 21.2 | Square 1:1, morph/zoom-blur transitions, dark smoky portrait bg, saturated subject + glow outline, loop-repeat second half |
| 3 | Moody loop close-up (@mauritsvd) | 80.1 | 18.9 | Dark cinematic, golden highlights, extreme face close-ups, long holds, dissolves, loop repeat |
| 4 | Loop-repeat blur (@prodz_axp) | 84.3 | vivid | Wide pitch vs extreme close-up contrast, motion-blur smear transitions, loop final third, deep blacks, neon green |
| 5 | Golden sepia vintage (@liciazk) | 70.4 | 17.9 | Strong warm sepia, olive muted greens, golden-brown skin, fast montage, no slow intro |
| 6 | Glitch accent (Neymar glitch) | vivid center | high | RGB-split glitch, horizontal slice displacement, red laser-glow eyes (hand VFX), red streak flash at peak, square 1:1 |
| 7 | HDR flash dribble (@mtsantxs Messi) | 144.3 | 21.2 | 3:4, dark portrait intro → bright washed HDR pitch, ~5s dribble segments, white flash burst every 8 beats (2 bars) at segment change, sparse cuts, no text |
| 8 | Split-hook goal montage (@filhodosonhei2 Ronaldo) | 119.9 | 32.9 | 3:4, split-screen face+wide hook, ~11s uncut goal build-up, flash burst at goal, then 0.6s celebration beat montage, motion-blur smear, desaturated white fade end, BPM ~118 |

## Rules extracted

- **Brightness floor:** measure reference mean luma; output must land near
  it. A bright-vivid reference (115) rendered at 78 is a failure the user
  will spot instantly ("too dark"). Lift shadows, never crush the toe
  below the reference family.
- **Preset detection beats fixed grade:** sepia = warmth>0.12 +
  saturation<0.72 + brightness<0.42; moody = brightness<0.35 + long median
  shot; subject-pop loop = mid brightness + low warmth + BPM 110–140 +
  duration ≥35s; loop-blur = long median shot + BPM ≥140.
- **Loop structure is a real trait:** final third repeats best earlier
  moments on the beat (refs 2, 3, 4). Implement as segment-window reuse.
- **Transitions hide from scene detection:** dissolves/morph/motion-blur
  give few hard cuts. Lower scene threshold (0.35→0.22) when <6 cuts,
  dedupe detections <0.25s apart (flash pairs).
- **Aspect is part of style:** 9:16, 1:1, 3:4, 4:3 all appear. Keep the
  reference aspect as an option; default 9:16 for Shorts/Reels.
- **No captions** in any of the six; tiny watermark only. Don't invent
  hook text for football montage unless the user asks.
- **Glitch/red accent:** RGB channel shift + slice offset for 2–4 frames
  at beat cuts; red streak flash at peak. Eye-glow is hand VFX — Phase 2
  (face landmarks), say so honestly.
- **Music:** every reference track is copyrighted. Copy BPM/beat only,
  synthesize or license your own audio.

- **Bar-level flash (ref 7):** when footage is one continuous skill run,
  don't cut every beat — flash burst on the downbeat every 8 beats
  (2 bars) at segment changes. Brightness arc dark intro → bright body
  is a valid structure; measure both ends.
- **Two-phase pacing (ref 8):** goal edits keep the build-up uncut
  (~11s, split-screen face+wide hook), flash burst at the goal/peak,
  then fast 0.5–0.7s beat montage for celebration only. Cutting the
  build-up every beat kills the tension.
