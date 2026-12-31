---
name: beat-sync
description: Frame-accurate beat synchronization for viral edits — detect the song's beat grid (librosa beat_track + onset refinement + downbeat phase), quantize every cut/flash/zoom/shake/speed-ramp boundary onto beats at 30fps, and verify mean cut-to-beat offset < 30ms before sending. Use for ANY music-driven edit; this is the #1 skill.
---

# 🥁 Beat Sync — The #1 Rule (100/100)

> **The video must match the song beat 100/100.** This is the single most
> important skill in viral editing. A beautiful grade with off-beat cuts
> feels broken; a plain edit locked to the beat feels professional.
> — learned from the owner, 2026-12-31

## The failure this prevents

Naive pipeline: estimate integer BPM → shot length = target ÷ segments.
The division destroys beat alignment — every cut drifts further off the
grid. Measured on a real Neymar-reference/Haaland render: **mean cut
offset 83ms, max 166ms** (a sixth of a second late — clearly visible).
After this skill: **mean ~9–10ms, max ~16ms** (under half a 30fps frame).

## Recipe

### 1. Detect a precise beat grid (never integer BPM alone)
- Extract mono 22050Hz WAV with FFmpeg.
- `librosa.onset.onset_strength` (hop 256 ≈ 11.6ms) →
  `librosa.beat.beat_track(units="time")`.
- **Refine each beat**: snap to the strongest onset peak within ±0.10s,
  parabolic interpolation on the onset envelope → ~ms precision.
- BPM = 60 / median inter-beat interval (float, e.g. 180.23 — not 180).
- **Downbeat phase** (0–3): the every-4th-beat offset whose onsets are
  strongest. Cuts starting on downbeats feel musical; off-phase cuts
  feel wrong even when "on a beat".
- Fallback (no librosa/audio): uniform grid from onset-interval BPM —
  still quantize cuts to it exactly.

### 2. Quantize boundaries, never divide duration
- Beats-per-shot `k = round(reference_median_shot / beat_period)`.
- Segment boundaries = every k-th beat starting at the downbeat,
  each **frame-quantized**: `round(t*30)/30`.
- Segment lengths therefore vary by ±1 frame. That is correct.
  `shot = target / nseg` is the bug — never do it.
- End the video on a beat when one is within one period of target.

### 3. Everything lands on boundaries
- Cuts: segment boundaries (exact frame counts per segment:
  `fps=30,trim=end_frame=round(seg_len*30)`).
- White flash / glitch / motion-blur: enable window starts **at** the
  boundary (`between(t,bound,bound+0.05)`), never centered before it.
- Beat shake: window `[bound, bound+0.10]`, decaying amplitude.
- Zoom punch-ins and speed ramps: segment-internal, but ramp
  boundaries are segment boundaries = beats. Peak/impact segment
  starts on a downbeat when possible.
- Hook text in/out, loop-repeat return point: beat boundaries.

### 4. Audio source decides the grid
- **User provides music** → detect ITS grid, trim music to the first
  downbeat (`ffmpeg -ss <downbeat_time>`), cuts on its beats. This is
  the only true 100/100: the actual song drives the edit.
- **Synthesized beat** → generate kick exactly on grid times (sample
  accurate), hat at half-beat, snare on beats 2/4. Cuts on same grid.
  Never copy the reference's copyrighted song — copy tempo/grid only.
- Original clip audio stays low under the beat; it must not fight it.

### 5. Verify numerically, iterate until < 30ms mean
```python
stats = beat_offset_stats(cut_times, beat_times)  # mean/max ms
```
- Planned check: boundaries vs grid (should be ≤ ~17ms = half frame).
- Rendered check: scene-detect cuts in output + onset peaks in output
  audio vs grid (`measure_output_sync`). Scene detection has false
  positives from internal motion — judge by boundaries that match.
- If mean ≥ 30ms: fix grid/quantization, re-render. Do not send.
- Report the measured number honestly; "on beat" is a measurement,
  not a vibe.

## Reference numbers (2026-12-31 test)
- Reference Neymar edit: 180.23 BPM (double-time), downbeat phase 0,
  its own cuts mean 71ms from beats (human editor, flash frames).
- Old pipeline output: mean 83ms / max 166ms planned offset.
- Beat-sync pipeline: synthesized grid mean 10.0ms / max 16.3ms;
  user-music grid mean 8.9ms / max 15.8ms. ✅ < 30ms target.

## Pitfalls
- Double/half tempo: phonk/football edits often track at 2× (180 vs 90).
  Either grid works if cuts use the same one as the audio — consistency
  beats "correct" tempo.
- Beat trackers drift on breakdowns/intros: refine with onsets, and
  prefer the grid of the section you actually use.
- AAC encoder delay (~20–50ms) can shift audio vs video: mux with
  `-movflags +faststart`, check onset alignment in the final file.
- 24/25fps sources: quantize to OUTPUT fps (30), not source fps.
