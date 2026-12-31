#!/usr/bin/env python3
"""Reference style-copy engine for NextGen Media Editor Bot.

Phase 1 core: analyze a reference video (cut pace, beat, color, aspect,
text presence) into a StyleSpec, then render the user's normal video in
that style: 9:16 crop, beat-synced cuts, slow-mo/speed ramps, zoom
punch-ins, color grade, big hook text, generated beat (never copies the
reference's copyrighted music).

Stdlib + numpy + Pillow + ffmpeg only (light on the shared VM).
"""
import json
import math
import os
import re
import struct
import subprocess
import tempfile
import wave

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_BN = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"


def _run(cmd, timeout=600):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def probe(path):
    r = _run(["ffprobe", "-v", "error", "-show_entries",
              "format=duration:stream=codec_type,width,height",
              "-of", "json", path], timeout=60)
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    return {"duration": float(d.get("format", {}).get("duration") or 0),
            "width": int(v.get("width") or 0), "height": int(v.get("height") or 0),
            "has_audio": any(s.get("codec_type") == "audio" for s in d.get("streams", []))}


def scene_cuts(path, threshold=0.35):
    # Downscale + fps cap: much faster, and morph/zoom-blur transitions
    # (ref 2, TikTok @phanx.ae Neymar edit) score below 0.35, so a
    # high threshold alone reported only 3 shots for a 40s montage.
    def _detect(th):
        r = _run(["ffmpeg", "-v", "info", "-i", path, "-vf",
                  f"scale=270:-2,fps=15,select='gt(scene,{th})',showinfo",
                  "-an", "-f", "null", "-"], timeout=300)
        return [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    cuts = _detect(threshold)
    if len(cuts) < 6:
        cuts = _detect(0.22)
    # dedupe flash-frame pairs / double detections <0.25s apart
    out = []
    for c in sorted(round(c, 3) for c in cuts if c > 0.2):
        if not out or c - out[-1] > 0.25:
            out.append(c)
    return out


def color_stats(path, duration):
    """Mean saturation / brightness / warmth from sampled frames."""
    try:
        import numpy as np
        from PIL import Image
    except Exception:
        return {"saturation": 0.45, "brightness": 0.5, "warmth": 0.0, "text_guess": False}
    sats, brs, warms, text_hits = [], [], [], 0
    with tempfile.TemporaryDirectory() as td:
        n = 8
        for i in range(n):
            t = duration * (i + 0.5) / n
            fp = os.path.join(td, f"f{i}.png")
            _run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", path,
                  "-frames:v", "1", "-vf", "scale=160:-2", fp], timeout=60)
            if not os.path.exists(fp):
                continue
            im = np.asarray(Image.open(fp).convert("RGB"), dtype=float) / 255.0
            mx, mn = im.max(axis=2), im.min(axis=2)
            sats.append(float(((mx - mn) / np.maximum(mx, 1e-6)).mean()))
            brs.append(float(mx.mean()))
            warms.append(float(im[..., 0].mean() - im[..., 2].mean()))
            # crude caption guess: high-contrast rows in bottom third
            gray = im.mean(axis=2)
            bottom = gray[int(gray.shape[0] * 0.72):, :]
            if bottom.size and float((np.abs(np.diff(bottom, axis=0)) > 0.35).mean()) > 0.02:
                text_hits += 1
    if not sats:
        return {"saturation": 0.45, "brightness": 0.5, "warmth": 0.0, "text_guess": False}
    return {"saturation": round(sum(sats) / len(sats), 3),
            "brightness": round(sum(brs) / len(brs), 3),
            "warmth": round(sum(warms) / len(warms), 3),
            "text_guess": text_hits >= 3}


def estimate_bpm(path):
    """Onset-energy peak interval -> BPM. Fallback 140."""
    try:
        import numpy as np
        with tempfile.TemporaryDirectory() as td:
            wav = os.path.join(td, "a.wav")
            r = _run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vn",
                      "-ac", "1", "-ar", "22050", wav], timeout=120)
            if r.returncode != 0 or not os.path.exists(wav):
                return 140
            w = wave.open(wav)
            frames = w.readframes(w.getnframes())
            sr = w.getframerate()
            x = np.frombuffer(frames, dtype=np.int16).astype(float) / 32768.0
        hop = 512
        energy = np.array([float((x[i:i + hop] ** 2).mean())
                           for i in range(0, max(len(x) - hop, 1), hop)])
        onset = np.maximum(np.diff(energy), 0)
        if len(onset) < 40 or onset.max() <= 0:
            return 140
        thresh = onset.mean() + 1.2 * onset.std()
        peaks, last = [], -10
        for i in range(1, len(onset) - 1):
            if onset[i] > thresh and onset[i] >= onset[i - 1] and onset[i] >= onset[i + 1] \
                    and i - last >= 8:
                peaks.append(i)
                last = i
        if len(peaks) < 6:
            return 140
        intervals = np.diff(peaks) * hop / sr
        intervals = intervals[(intervals > 0.25) & (intervals < 1.2)]
        if len(intervals) < 4:
            return 140
        bpm = 60.0 / float(np.median(intervals))
        while bpm < 90:
            bpm *= 2
        while bpm > 180:
            bpm /= 2
        return int(round(bpm))
    except Exception:
        return 140


# ---------- beat sync: THE #1 rule (owner, 2026-12-31) ----------
# Video must match the song beat 100/100. Cuts, flashes, zooms and
# shakes land exactly on beats, frame-accurate at 30fps, verified by
# measuring cut/onset offsets (target mean < 30ms, ideally < 17ms =
# half a frame). See skills/beat-sync/SKILL.md in the public repo.
FPS = 30


def _load_librosa():
    try:
        import librosa
        return librosa
    except Exception:
        try:
            import site
            import sys
            for cand in (site.getusersitepackages(),
                         os.path.expanduser("~/.local/lib/python3.12/site-packages")):
                if cand and os.path.isdir(cand) and cand not in sys.path:
                    sys.path.append(cand)
            import librosa
            return librosa
        except Exception:
            return None


def _extract_wav(path, sr=22050):
    td = tempfile.mkdtemp()
    wav = os.path.join(td, "a.wav")
    r = _run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vn",
              "-ac", "1", "-ar", str(sr), wav], timeout=180)
    return wav if r.returncode == 0 and os.path.exists(wav) else None


def beat_grid(path):
    """Precise beat grid of an audio/video file.

    librosa beat_track + onset-envelope refinement: each beat is
    snapped to the strongest onset within +-0.10s with parabolic
    interpolation (~ms precision). Downbeat phase (0..3) = the
    every-4th-beat offset with strongest onsets. Falls back to a
    uniform grid from estimate_bpm when librosa/audio is missing.
    Returns {bpm, beat_times, downbeat_phase, onsets, source}."""
    import numpy as np
    dur = probe(path)["duration"]
    librosa = _load_librosa()
    wav = _extract_wav(path) if librosa is not None else None
    if librosa is not None and wav:
        try:
            y, sr = librosa.load(wav, sr=22050, mono=True)
            hop = 256
            onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
            tempo, beats = librosa.beat.beat_track(
                onset_envelope=onset_env, sr=sr, hop_length=hop, units="time")
            beats = [float(b) for b in beats if 0 <= b <= dur]
            if len(beats) >= 4:
                # refine: snap to local onset peak, parabolic interp
                refined = []
                for b in beats:
                    c = int(round(b * sr / hop))
                    lo = max(1, c - int(0.10 * sr / hop))
                    hi = min(len(onset_env) - 2, c + int(0.10 * sr / hop))
                    if hi <= lo:
                        refined.append(b)
                        continue
                    k = lo + int(np.argmax(onset_env[lo:hi + 1]))
                    a, bb, cc = onset_env[k - 1], onset_env[k], onset_env[k + 1]
                    denom = (a - 2 * bb + cc)
                    delta = 0.5 * (a - cc) / denom if denom != 0 else 0.0
                    refined.append(round((k + max(-1, min(1, delta))) * hop / sr, 4))
                # dedupe / keep monotonic
                beats = []
                for b in refined:
                    if not beats or b - beats[-1] > 0.15:
                        beats.append(b)
                diffs = np.diff(beats)
                bpm = float(60.0 / np.median(diffs)) if len(diffs) else float(tempo)
                # downbeat phase: strongest onsets every 4 beats
                strengths = []
                for ph in range(4):
                    idx = [int(round(beats[i] * sr / hop))
                           for i in range(ph, len(beats), 4)]
                    strengths.append(float(np.mean(
                        [onset_env[min(i, len(onset_env) - 1)] for i in idx])) if idx else 0)
                onsets = librosa.onset.onset_detect(
                    onset_envelope=onset_env, sr=sr, hop_length=hop, units="time")
                return {"bpm": round(bpm, 2), "beat_times": beats,
                        "downbeat_phase": int(np.argmax(strengths)),
                        "onsets": [round(float(o), 4) for o in onsets],
                        "source": "librosa"}
        except Exception:
            pass
    bpm = float(estimate_bpm(path))
    beat = 60.0 / max(bpm, 60)
    return {"bpm": bpm,
            "beat_times": [round(i * beat, 4) for i in range(int(dur / beat) + 1)],
            "downbeat_phase": 0, "onsets": [], "source": "fallback-uniform"}


def quantize_to_frames(t, fps=FPS):
    """Nearest output frame boundary (frame-accurate cut placement)."""
    return round(round(t * fps) / fps, 4)


def beat_boundaries(beat_times, target, shot_hint, downbeat_phase=0):
    """Segment boundaries ON beats: every k beats closest to the
    reference median shot, preferring downbeats, frame-quantized.
    Returns (boundaries incl. 0 and end, beats_per_shot)."""
    if len(beat_times) < 2:
        beat = max(shot_hint, 0.3)
        n = max(6, int(round(target / beat)))
        return [quantize_to_frames(i * target / n) for i in range(n + 1)], 1
    period = float(sorted([b - a for a, b in zip(beat_times, beat_times[1:])])
                   [len(beat_times) // 2 - 1]) if len(beat_times) > 2 else 0.45
    k = max(1, int(round(shot_hint / max(period, 0.1))))
    # start on a downbeat when possible so cuts feel musical
    start_idx = downbeat_phase if downbeat_phase < len(beat_times) else 0
    # shift grid so first boundary is t=0 (music trimmed to downbeat)
    offset = beat_times[start_idx]
    grid = [b - offset for b in beat_times[start_idx:] if b - offset <= target + period]
    bounds = [0.0]
    i = 0
    while True:
        i += k
        if i >= len(grid) or grid[i] >= target - period * 0.5:
            break
        bounds.append(quantize_to_frames(grid[i]))
    # end exactly on a beat if one is close, else frame-quantized target
    end_candidates = [quantize_to_frames(g) for g in grid if abs(g - target) <= period]
    bounds.append(min(end_candidates, key=lambda g: abs(g - target))
                  if end_candidates else quantize_to_frames(target))
    # enforce min segment 0.3s, monotonic
    clean = [bounds[0]]
    for b in bounds[1:]:
        if b - clean[-1] >= 0.3:
            clean.append(b)
    if len(clean) < 3:
        clean = [quantize_to_frames(i * target / 6) for i in range(7)]
    return clean, k


def beat_offset_stats(cut_times, beat_times):
    """Mean/max |cut - nearest beat| in ms. The self-check number."""
    if not cut_times or not beat_times:
        return {"mean_ms": None, "max_ms": None, "cuts": len(cut_times or [])}
    offs = [min(abs(c - b) for b in beat_times) * 1000 for c in cut_times]
    return {"mean_ms": round(sum(offs) / len(offs), 1),
            "max_ms": round(max(offs), 1), "cuts": len(offs)}


def measure_output_sync(out_path, beat_times):
    """Verify a rendered file: scene-cut times + audio onset peaks vs
    the beat grid. Returns offset stats for both."""
    cuts = scene_cuts(out_path, threshold=0.22)
    grid = beat_grid(out_path)
    return {"cut_offsets": beat_offset_stats(cuts, beat_times),
            "detected_cuts": cuts,
            "audio_bpm": grid["bpm"],
            "audio_beat_offsets": beat_offset_stats(grid["beat_times"], beat_times)}


def analyze_reference(path):
    info = probe(path)
    dur = info["duration"]
    cuts = scene_cuts(path)
    bounds = [0.0] + cuts + [dur]
    shots = [round(b - a, 3) for a, b in zip(bounds, bounds[1:]) if b - a > 0.15]
    shots_sorted = sorted(shots) or [1.0]
    median_shot = shots_sorted[len(shots_sorted) // 2]
    stats = color_stats(path, dur)
    spec = {
        "duration": round(dur, 2),
        "width": info["width"], "height": info["height"],
        "vertical": info["height"] >= info["width"],
        "cuts": cuts, "shot_count": len(shots),
        "median_shot": round(median_shot, 3),
        "bpm": 140,
        **stats,
    }
    if info["has_audio"]:
        grid = beat_grid(path)
        spec["bpm"] = grid["bpm"]
        spec["beat_times"] = grid["beat_times"]
        spec["downbeat_phase"] = grid["downbeat_phase"]
        spec["beat_source"] = grid["source"]
        # how on-beat is the reference itself?
        spec["ref_cut_beat_offsets"] = beat_offset_stats(cuts, grid["beat_times"])
    return spec


def _closeup_scores(path, duration):
    """[(time, score)] — skin-tone ratio + edge detail per 0.5s sample."""
    try:
        import numpy as np
        from PIL import Image
    except Exception:
        return [(duration / 2, 0.0)]
    out = []
    with tempfile.TemporaryDirectory() as td:
        r = _run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
                  "fps=2,scale=160:-2", os.path.join(td, "f%04d.png")], timeout=300)
        if r.returncode != 0:
            return [(duration / 2, 0.0)]
        for name in sorted(os.listdir(td)):
            idx = int(name[1:5]) - 1
            t = idx * 0.5 + 0.25
            im = np.asarray(Image.open(os.path.join(td, name)).convert("RGB"),
                            dtype=float) / 255.0
            r_, g_, b_ = im[..., 0], im[..., 1], im[..., 2]
            skin = ((r_ > 0.35) & (r_ > g_) & (g_ > b_) &
                    (r_ - b_ > 0.08) & (r_ - b_ < 0.45)).mean()
            gray = im.mean(axis=2)
            detail = float(np.abs(np.diff(gray, axis=1)).mean())
            out.append((round(t, 2), round(float(skin) * 2.2 + detail * 1.5, 4)))
    return out or [(duration / 2, 0.0)]


def _beat_wav(path, duration, bpm, beat_times=None):
    sr = 44100
    beat = 60.0 / max(bpm, 60)
    out = [0.0] * int(sr * duration)

    def add(t, f, d, amp, decay):
        s = int(t * sr)
        for i in range(int(d * sr)):
            if s + i < len(out):
                out[s + i] += amp * math.sin(2 * math.pi * f * i / sr) * math.exp(-decay * i / sr)

    times = [t for t in (beat_times or []) if 0 <= t < duration] or \
        [i * beat for i in range(int(duration / beat) + 1)]
    for n, t in enumerate(times):
        add(t, 55, 0.35, 0.9, 10)
        add(t + beat / 2, 6500, 0.04, 0.10, 70)
        if n % 2 == 1:
            add(t, 190, 0.14, 0.32, 26)
        add(t, [110, 110, 130.8, 98][(n // 4) % 4], beat * 0.9, 0.22, 4)
    w = wave.open(path, "w")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(b"".join(struct.pack("<h", max(-32767, min(32767, int(x * 20000))))
                            for x in out))
    w.close()


def _esc_text(s):
    return (s.replace("\\", "").replace(":", "\\:").replace("'", "")
             .replace("%", "\\%").replace("[", "").replace("]", ""))[:40]


def render_style_copy(ref_path, normal_path, out_path, title="", spec=None,
                      max_dur=20.0, music_path=None):
    """Render normal_path in reference style. Returns StyleSpec dict.

    Beat sync (#1 rule): if music_path is given, its detected beat
    grid drives every cut/flash/shake/zoom and the music is the
    soundtrack (trimmed to a downbeat). Otherwise a beat is
    synthesized on the reference BPM grid and cuts land exactly on
    that grid. Segment boundaries are frame-quantized (30fps)."""
    spec = spec or analyze_reference(ref_path)
    info = probe(normal_path)
    ndur = info["duration"]
    if ndur < 2:
        raise ValueError("normal video too short")
    target = min(spec["duration"] or 15.0, max_dur, 20.0)
    target = max(target, 6.0)
    # Moody loop close-up preset (ref 3, TikTok @mauritsvd Neymar
    # "Gata only", 2026-12-31): dark cinematic face close-ups, slow
    # push-ins, loop-repeat structure, golden glow background, no text.
    # Detected by dark mean luma + few hard cuts (slow dissolves make
    # median_shot huge) + only mild warmth (vs golden-sepia preset).
    moody_loop = (spec.get("brightness", 0.5) < 0.35
                  and spec.get("warmth", 0) <= 0.12
                  and spec.get("median_shot", 0) > 3.0)
    # Loop-repeat blur preset (ref 4, TikTok @prodz_axp Neymar edit,
    # 2026-12-31): long held shots + extreme face close-ups, second
    # half repeats the best moments on the beat, motion/zoom-blur
    # transitions, saturated HDR grade with deep blacks (YAVG 84.3,
    # BPM ~161; median_shot 1.47 with current downscaled detector,
    # longer than @owljr fast montage 0.93).
    loop_repeat = (not moody_loop
                   and spec.get("median_shot", 0) >= 1.2
                   and spec.get("brightness", 0.5) >= 0.42
                   and spec.get("saturation", 0) >= 0.48
                   and spec.get("bpm", 0) >= 150)
    # Subject-pop loop preset (ref 2, TikTok @phanx.ae Neymar edit,
    # 2026-12-31): long square loop, wide goal build-up then stylized
    # portraits — desaturated/dark smoky background, subject color
    # pops with glow outline, heavy motion blur + ghost trails,
    # morph transitions, second half repeats best moments.
    # YAVG 98.4 / SATAVG 21.2 (vs @owljr bright 115.6/25.0), BPM 126.
    subject_pop = (not moody_loop and not loop_repeat
                   and 0.38 <= spec.get("brightness", 0.5) < 0.47
                   and spec.get("warmth", 0) < 0.06
                   and 0.38 <= spec.get("saturation", 0.45) < 0.52
                   and 110 <= spec.get("bpm", 0) <= 140
                   and spec.get("duration", 0) >= 35)
    spec["style_preset"] = ("moody_loop_closeup" if moody_loop else
                            "loop_repeat_blur" if loop_repeat else
                            "subject_pop_loop" if subject_pop else
                            spec.get("style_preset", "bright_vivid"))
    shot_hint = min(max(spec["median_shot"], 0.55), 2.2 if moody_loop else 1.6)
    # --- beat grid (#1 rule: 100/100 beat match) ---
    if music_path:
        mgrid = beat_grid(music_path)
        grid_beats, grid_phase = mgrid["beat_times"], mgrid["downbeat_phase"]
        grid_bpm, grid_source = mgrid["bpm"], "user-music:" + mgrid["source"]
        music_offset = grid_beats[grid_phase] if grid_phase < len(grid_beats) else 0.0
    else:
        # synthesized beat on the reference grid: exact by construction
        period = 60.0 / max(spec["bpm"], 60)
        grid_beats = [round(i * period, 4) for i in range(int(target / period) + 3)]
        grid_phase, grid_bpm = 0, spec["bpm"]
        grid_source, music_offset = "synthesized", 0.0
    bounds, beats_per_shot = beat_boundaries(grid_beats, target, shot_hint, grid_phase)
    seg_lens = [round(b - a, 4) for a, b in zip(bounds, bounds[1:])]
    nseg = len(seg_lens)
    target = bounds[-1]
    shot = sorted(seg_lens)[len(seg_lens) // 2]
    # planned sync accuracy: boundaries vs (shifted) beat grid
    shifted_grid = [round(b - music_offset, 4) for b in grid_beats]
    planned_sync = beat_offset_stats(bounds[1:-1], shifted_grid)

    # sample windows spread over the normal video, keep chronological order
    speeds = []
    for i in range(nseg):
        if i == 0:
            speeds.append(0.7)          # slow-mo opener (reference close-ups)
        elif i == nseg // 3:
            speeds.append(0.55)         # peak: approach
        elif i == nseg // 3 + 1:
            speeds.append(0.42)         # peak: slow-mo impact
        elif i == nseg // 3 + 2:
            speeds.append(0.75)         # peak: ball in, zoom holds
        elif i % 3 == 2:
            speeds.append(0.85 if moody_loop else 1.25)  # moody: no ramp-up
        else:
            speeds.append(1.0)
    # v2: face track + motion track + action peak (shot/goal moment)
    faces = face_track(normal_path)
    motion = motion_track(normal_path)
    peak_t = peak_time(motion, faces, ndur)
    peak_i = nseg // 3
    scores = _closeup_scores(normal_path, ndur)
    segs = []
    used = []
    for i in range(nseg):
        need = seg_lens[i] * speeds[i]
        if peak_i <= i <= peak_i + 2:
            # peak moment across 3 segments: approach -> impact -> in-net
            k = i - peak_i
            base = peak_t - seg_lens[peak_i] * speeds[peak_i] * 0.9
            start = base + sum(seg_lens[peak_i + j] * speeds[peak_i + j] for j in range(k))
            start = min(max(start, 0), max(ndur - need, 0))
            used.append(start + need / 2)
            segs.append((round(start, 3), round(need, 3), speeds[i]))
            continue
        anchor = (i + 0.5) / nseg * ndur
        # opener + post-peak celebration: prefer big-face moments
        want_face = (i == 0) or (i > peak_i + 2 and i % 2 == 0)
        best_t, best_s = anchor, -1e9
        for t, sc in scores:
            if any(abs(t - u) < 0.8 for u in used):
                continue
            s = sc - abs(t - anchor) / max(ndur, 1) * (0.30 if i < nseg//2 else 0.55)
            f = _face_at(faces, t)
            if f:
                s += (1.6 if want_face else 0.5) * min(f[3] / 0.25, 1.0) - abs(f[1] - 0.5) * 0.7
            elif want_face:
                s -= 0.8
            if s > best_s:
                best_s, best_t = s, t
        used.append(best_t)
        start = min(max(best_t - need / 2, 0), max(ndur - need, 0))
        segs.append((round(start, 3), round(need, 3), speeds[i]))

    if (loop_repeat or subject_pop) and nseg >= 9:
        # ref 4 / ref 2 structure: final third loops earlier best moments again
        # (same face/action clips return on the beat). Reuse the source
        # window from a third earlier, keep this segment's speed.
        third = nseg // 3
        for i in range(nseg - third, nseg):
            src = segs[i - third]
            segs[i] = (src[0], segs[i][1], segs[i][2])

    # v3 color grade (2026-12-31, owner: v2 too dark; TikTok ref @owljr
    # Neymar edit YAVG 115.6 vs v2 output 78.5): bright vivid look —
    # lifted shadows (no black crush), brightness floor toward reference,
    # warm highlights, saturated greens/yellows, gentle vignette only.
    sat = min(max(1.05 + spec["saturation"] * 0.7, 1.15), 1.55)
    # brightness floor: never grade darker than reference mean luma
    bright = min(max((spec.get("brightness", 0.45) - 0.38) * 0.35, 0.0), 0.06)
    grade = ("curves=all='0/0.035 0.18/0.205 0.5/0.555 0.82/0.905 1/1',"
             f"eq=saturation={sat:.2f}:contrast=1.06:brightness={bright:.3f},"
             "colorbalance=rs=0.03:gs=0.005:bs=-0.035:rm=0.015:bm=-0.015:"
             "rh=0.08:gh=0.02:bh=-0.06,"
             "unsharp=5:5:0.8:5:5:0.0,vignette=PI/5.5,"
             "noise=alls=3:allf=t+u")
    # Golden-sepia vintage preset (ref 5, TikTok @liciazk Neymar
    # "shape of you", 2026-12-31): reference itself is warm, muted and
    # darker (YAVG 70.4, SATAVG 17.9) — sepia/golden grade, desaturated
    # greens, stronger vignette. Detect from spec and grade that way
    # instead of forcing the bright-vivid look.
    if (spec.get("warmth", 0) > 0.12 and spec["saturation"] < 0.72
            and spec.get("brightness", 0.5) < 0.42):
        grade = ("curves=all='0/0.02 0.25/0.24 0.5/0.52 0.8/0.85 1/0.98',"
                 "eq=saturation=0.82:contrast=1.08:brightness=0.01,"
                 "colorbalance=rs=0.10:gs=0.03:bs=-0.12:rm=0.06:bm=-0.07:"
                 "rh=0.12:gh=0.04:bh=-0.10,"
                 "hue=h=-6,"
                 "unsharp=5:5:0.7:5:5:0.0,vignette=PI/4.6,"
                 "noise=alls=4:allf=t+u")
    glow_op = 0.08
    if subject_pop:
        # Subject pops, background falls back: stronger contrast +
        # vignette + glow, but brightness floor kept (ref YAVG 98.4 —
        # moody, never as dark as the rejected v2 at 78.5).
        grade = ("curves=all='0/0.03 0.18/0.19 0.5/0.54 0.82/0.91 1/1',"
                 "eq=saturation=1.28:contrast=1.12:brightness=0.03,"
                 "colorbalance=rs=0.02:gs=0.0:bs=-0.02:rm=0.01:bm=-0.01:"
                 "rh=0.05:gh=0.01:bh=-0.04,"
                 "unsharp=5:5:0.9:5:5:0.0,vignette=PI/4.8,"
                 "noise=alls=3:allf=t+u")
        glow_op = 0.14
    if moody_loop:
        # dark cinematic but face stays lit: lifted toe, strong contrast,
        # warm golden highlights, teal-ish shadows, deep vignette, glow.
        grade = ("curves=all='0/0.015 0.2/0.16 0.5/0.52 0.82/0.92 1/1',"
                 "eq=saturation=0.98:contrast=1.14:brightness=0.02,"
                 "colorbalance=rs=-0.02:gs=0.0:bs=0.04:rm=0.02:bm=-0.02:"
                 "rh=0.10:gh=0.03:bh=-0.08,"
                 "unsharp=5:5:0.9:5:5:0.0,vignette=PI/4.2,"
                 "noise=alls=3:allf=t+u")
        glow_op = 0.14
    if loop_repeat:
        # saturated HDR: deep blacks but lifted toe (never crush to the
        # too-dark v2 look), neon greens, warm skin, strong clarity.
        grade = ("curves=all='0/0.02 0.18/0.17 0.5/0.55 0.82/0.92 1/1',"
                 f"eq=saturation={min(max(sat, 1.42), 1.6):.2f}:contrast=1.12:"
                 f"brightness={max(bright, 0.02):.3f},"
                 "colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.02:bm=-0.02:"
                 "rh=0.07:gh=0.02:bh=-0.05,"
                 "unsharp=5:5:1.0:5:5:0.0,vignette=PI/4.8,"
                 "noise=alls=2:allf=t+u")
        glow_op = 0.10

    parts, labels = [], []
    iw, ih = max(info["width"], 2), max(info["height"], 2)
    base_cw = min(iw, ih * 9 / 16)
    for i, (start, need, speed) in enumerate(segs):
        mid = start + need / 2
        face = _face_at(faces, mid)
        if peak_i <= i <= peak_i + 2:
            # punch zoom-in close following action centroid, slow-mo impact
            k = i - peak_i
            cx0, cy0 = _track_at(motion, start + need * 0.25, (0.45, 0.38))
            cy0 = min(max(cy0, 0.30), 0.46)
            cx1, cy1 = _track_at(motion, start + need * 0.85, (cx0, cy0))
            cy1 = min(max(cy1, 0.30), 0.46)
            dur_out = need / speed
            vf = (f"[0:v]trim=start={start}:duration={need},"
                  f"setpts=(PTS-STARTPTS)/{speed},"
                  f"scale=w=-2:h='1280*(1.10+1.05*({k}+t/{dur_out:.3f})/3)':eval=frame,"
                  f"crop=720:1280:"
                  f"x='min(max(iw*({cx0:.3f}+({cx1-cx0:.3f})*t/{dur_out:.3f})-360,0),iw-720)':"
                  f"y='min(max(ih*({cy0:.3f}+({cy1-cy0:.3f})*t/{dur_out:.3f})-640,0),ih-1280)',"
                  f"fps=30,trim=end_frame={max(1, round(seg_lens[i] * FPS))},setpts=PTS-STARTPTS,setsar=1[v{i}]")
        elif face and face[3] > 0.05:
            # face-centered crop: face fully in frame, headroom, upper third
            _, fcx, fcy, fw = face
            crop_w = min(base_cw, max(fw * iw / 0.31, fw * iw * 2.1))
            zoom = base_cw / max(crop_w, 60)
            crop_h = ih / zoom
            cx = min(max(fcx, crop_w / iw / 2), 1 - crop_w / iw / 2)
            cy = min(max(fcy + crop_h / ih * 0.17, crop_h / ih / 2),
                     1 - crop_h / ih / 2)
            vf = (f"[0:v]trim=start={start}:duration={need},"
                  f"setpts=(PTS-STARTPTS)/{speed},"
                  f"crop=w='{base_cw:.1f}/{zoom:.3f}':h='ih/{zoom:.3f}'"
                  f":x='iw*{cx:.4f}-out_w/2':y='ih*{cy:.4f}-out_h/2',"
                  f"scale=720:1280:flags=lanczos,fps=30,trim=end_frame={max(1, round(seg_lens[i] * FPS))},setpts=PTS-STARTPTS,setsar=1[v{i}]")
        else:
            zoom = 1.18 if i % 2 == 1 else 1.0
            cx, cy = _track_at(motion, mid, (0.5, 0.42))
            crop_w = base_cw / zoom
            crop_h = ih / zoom
            cx = min(max(cx, crop_w / iw / 2), 1 - crop_w / iw / 2)
            cy = min(max(cy, crop_h / ih / 2), 1 - crop_h / ih / 2)
            vf = (f"[0:v]trim=start={start}:duration={need},"
                  f"setpts=(PTS-STARTPTS)/{speed},"
                  f"crop=w='{base_cw:.1f}/{zoom}':h='ih/{zoom}'"
                  f":x='iw*{cx:.4f}-out_w/2':y='ih*{cy:.4f}-out_h/2',"
                  f"scale=720:1280:flags=lanczos,fps=30,trim=end_frame={max(1, round(seg_lens[i] * FPS))},setpts=PTS-STARTPTS,setsar=1[v{i}]")
        parts.append(vf)
        labels.append(f"[v{i}]")
    concat = "".join(labels) + f"concat=n={nseg}:v=1:a=0[cat]"
    parts.append(concat)

    hook = _esc_text(title) if title else ""
    font = FONT_BN if any("\u0980" <= c <= "\u09ff" for c in hook) else FONT
    # soft glow (reference bloom): blurred copy screened over graded base
    parts.append(f"[cat]{grade},split[base][glow]")
    parts.append("[glow]gblur=sigma=22,eq=brightness=0.02:saturation=1.2[glowb]")
    post = f"[base][glowb]blend=all_mode=screen:all_opacity={glow_op}"
    if hook:
        post += (f",drawtext=fontfile='{font}':text='{hook}':fontsize=92:"
                 "fontcolor=white:borderw=6:bordercolor=black@0.85:"
                 "x=(w-text_w)/2:y=h*0.10:enable='between(t,0,2.6)'")
    # beat shake on cuts (velocity/phonk feel): 0.10s crop-offset shake,
    # amplitude decays; face stays in frame (small amp, then scale back)
    if nseg > 1:
        wins = "+".join(
            f"between(t,{bounds[i]:.3f},{bounds[i]+0.10:.3f})" for i in range(1, nseg))
        post += (f",crop=700:1244:x='10+8*sin(t*90)*({wins})'"
                 f":y='18+6*cos(t*80)*({wins})',scale=720:1280")
    # white flash on cuts (reference montage feel)
    for i in range(1, nseg):
        ct = bounds[i]
        post += (f",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.32:t=fill:"
                 f"enable='between(t,{ct:.3f},{ct + 0.05:.3f})'")
        if loop_repeat:
            # ref 4: horizontal motion-blur smear across the cut
            post += (f",avgblur=sizeX=22:sizeY=1:"
                     f"enable='between(t,{max(ct - 0.04, 0):.3f},{ct + 0.04:.3f})'")
    post += "[vout]"
    parts.append(post)

    with tempfile.TemporaryDirectory() as td:
        beat_path = os.path.join(td, "beat.wav")
        lut_path = os.path.join(td, "grade.cube")
        if write_hist_lut(ref_path, spec["duration"], normal_path, ndur, lut_path):
            parts = [p.replace("[cat]curves=", f"[cat]lut3d=file='{lut_path}',curves=")
                     for p in parts]
        if music_path:
            # user music is the soundtrack, trimmed to the downbeat so
            # its beats land exactly on the cut boundaries
            audio_input = ["-ss", str(music_offset), "-i", music_path]
        else:
            _beat_wav(beat_path, target + 0.5, grid_bpm, beat_times=shifted_grid)
            audio_input = ["-i", beat_path]
        # original audio: whole-clip, trimmed, low under generated beat
        parts.append(f"[0:a]atrim=0:{target},asetpts=PTS-STARTPTS,volume=0.30[aorig]")
        parts.append("[1:a]volume=0.85[abeat]")
        parts.append("[aorig][abeat]amix=inputs=2:duration=first:dropout_transition=0[aout]")
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", normal_path] + audio_input + [
               "-filter_complex", ";".join(parts),
               "-map", "[vout]", "-map", "[aout]",
               "-t", str(target), "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
               "-movflags", "+faststart", out_path]
        r = _run(cmd, timeout=900)
        if r.returncode != 0 or not os.path.exists(out_path):
            # retry without original audio (silent source)
            parts2 = [p for p in parts if "[aorig]" not in p and "amix" not in p
                      and "[abeat]" not in p]
            parts2.append("[1:a]volume=0.9[aout]")
            cmd = ["ffmpeg", "-y", "-v", "error", "-i", normal_path] + audio_input + [
                   "-filter_complex", ";".join(parts2),
                   "-map", "[vout]", "-map", "[aout]",
                   "-t", str(target), "-c:v", "libx264", "-preset", "veryfast",
                   "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                   "-movflags", "+faststart", out_path]
            r = _run(cmd, timeout=900)
            if r.returncode != 0:
                raise RuntimeError(f"style-copy render failed: {r.stderr[-800:]}")
    spec = dict(spec)
    spec["render"] = {"target_dur": round(target, 2), "segments": nseg,
                      "shot_len": round(shot, 3), "speeds": speeds,
                      "beat_sync": {"source": grid_source, "bpm": grid_bpm,
                                    "beats_per_shot": beats_per_shot,
                                    "boundaries": bounds,
                                    "planned_offsets": planned_sync},
                      "saturation_applied": round(sat, 2), "peak_time": round(peak_t, 2), "face_samples": len(faces)}
    return spec


# ---------- v2: face tracking, motion peak, histogram LUT grade ----------
_ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def _load_cv2():
    try:
        import cv2
        return cv2
    except Exception:
        try:
            import site
            import sys
            p = site.getusersitepackages()
            if p not in sys.path:
                sys.path.append(p)
            import cv2
            return cv2
        except Exception:
            return None


def _sample_frames(path, fps, width=384):
    """Yield (t, PIL RGB array float 0..1) sampled frames."""
    import numpy as np
    from PIL import Image
    out = []
    with tempfile.TemporaryDirectory() as td:
        r = _run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
                  f"fps={fps},scale={width}:-2", os.path.join(td, "f%04d.png")],
                 timeout=300)
        if r.returncode != 0:
            return out
        for name in sorted(os.listdir(td)):
            idx = int(name[1:5]) - 1
            im = np.asarray(Image.open(os.path.join(td, name)).convert("RGB"))
            out.append(((idx + 0.5) / fps, im))
    return out


def face_track(path):
    """[(t, cx, cy, fw)] normalized largest-face center/width per 0.25s.
    YuNet DNN if available; empty list otherwise (caller falls back)."""
    cv2 = _load_cv2()
    model = os.path.join(_ASSETS, "face_detection_yunet_2023mar.onnx")
    if cv2 is None or not os.path.exists(model):
        return []
    try:
        det = cv2.FaceDetectorYN.create(model, "", (320, 320), 0.65, 0.3, 200)
    except Exception:
        return []
    track = []
    for t, im in _sample_frames(path, 4, 512):
        h, w = im.shape[:2]
        try:
            det.setInputSize((w, h))
            _, faces = det.detect(cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
        except Exception:
            faces = None
        if faces is None or len(faces) == 0:
            continue
        # largest face, but ignore tiny crowd faces (<3.5% width)
        f = max(faces, key=lambda x: float(x[2]) * float(x[3]))
        fw = float(f[2]) / w
        if fw < 0.035:
            continue
        track.append((round(t, 2),
                      round((float(f[0]) + float(f[2]) / 2) / w, 4),
                      round((float(f[1]) + float(f[3]) / 2) / h, 4),
                      round(fw, 4)))
    return track


def motion_track(path):
    """[(t, cx, cy, energy)] motion centroid per 0.25s (frame diff)."""
    import numpy as np
    frames = _sample_frames(path, 4, 192)
    out, prev = [], None
    for t, im in frames:
        gray = im.astype(float).mean(axis=2)
        if prev is not None and prev.shape == gray.shape:
            d = np.abs(gray - prev)
            thr = max(float(d.mean()) + 1.5 * float(d.std()), 12.0)
            mask = d > thr
            if mask.sum() > 20:
                ys, xs = np.nonzero(mask)
                wts = d[mask]
                cx = float((xs * wts).sum() / wts.sum()) / gray.shape[1]
                cy = float((ys * wts).sum() / wts.sum()) / gray.shape[0]
            else:
                cx, cy = 0.5, 0.45
            r_, g_, b_ = im[..., 0].astype(float), im[..., 1].astype(float), im[..., 2].astype(float)
            green = float(((g_ > r_ + 18) & (g_ > b_ + 18)).mean())
            out.append((round(t, 2), round(cx, 4), round(cy, 4),
                        round(float(d.mean()), 2), round(green, 3)))
        prev = gray
    return out


def peak_time(motion, faces, duration):
    """Action peak: max smoothed motion energy where no large face is
    on screen (wide action shot, e.g. the shot/goal moment)."""
    if not motion:
        return duration / 3
    face_big = {round(t * 4) for t, cx, cy, fw in faces if fw > 0.12}
    # wide action shots (pitch/field dominant) beat crowd/close-up motion
    greens = [m[4] for m in motion if len(m) > 4]
    green_cut = 0.30 if greens and max(greens) > 0.30 else -1
    best_t, best_e = duration / 3, -1
    for i, m in enumerate(motion):
        t, cx, cy, e = m[:4]
        if green_cut > 0 and (len(m) <= 4 or m[4] < green_cut):
            continue
        if t < 0.8 or t > duration - 0.8:
            continue
        if round(t * 4) in face_big:
            continue
        window = [m[3] for m in motion[max(0, i - 2):i + 3]]
        # ignore scene-cut spikes (single huge frame)
        smooth = sorted(window)[len(window) // 2]
        if smooth > best_e:
            best_e, best_t = smooth, t
    return best_t


def _track_at(track, t, default=(0.5, 0.42)):
    if not track:
        return default
    near = min(track, key=lambda x: abs(x[0] - t))
    if abs(near[0] - t) > 1.2:
        return default
    return near[1], near[2]


def _face_at(faces, t):
    near = [f for f in faces if abs(f[0] - t) <= 0.6]
    return max(near, key=lambda f: f[3]) if near else None


def _pixels(path, duration, n=14):
    import numpy as np
    from PIL import Image
    chunks = []
    with tempfile.TemporaryDirectory() as td:
        for i in range(n):
            t = duration * (i + 0.5) / n
            fp = os.path.join(td, f"f{i}.png")
            _run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", path,
                  "-frames:v", "1", "-vf", "scale=160:-2", fp], timeout=60)
            if os.path.exists(fp):
                chunks.append(np.asarray(Image.open(fp).convert("RGB"),
                                         dtype=float).reshape(-1, 3) / 255.0)
    return np.concatenate(chunks) if chunks else None


def write_hist_lut(ref_path, ref_dur, normal_path, normal_dur, cube_path,
                   strength=0.58, size=33):
    """Per-channel histogram-matching LUT: normal colors -> reference
    colors, blended toward identity by (1-strength). Returns True if ok."""
    try:
        import numpy as np
        ref = _pixels(ref_path, ref_dur)
        norm = _pixels(normal_path, normal_dur)
        if ref is None or norm is None:
            return False
        # luminance CDF match (preserves hue/saturation, unlike
        # per-channel match which desaturates), blended to identity
        def lum(a):
            return a @ np.array([0.2126, 0.7152, 0.0722])
        qs = np.linspace(0, 1, 257)
        src_q = np.quantile(lum(norm), qs)
        dst_q = np.quantile(lum(ref), qs)
        xs = np.linspace(0, 1, 256)
        lum_map = np.interp(xs, src_q, dst_q)
        # small channel-mean shift toward reference palette
        shift = (ref.mean(axis=0) - norm.mean(axis=0)) * 0.35
        maps = []
        for c in range(3):
            maps.append(np.clip(xs + shift[c], 0, 1))  # placeholder, replaced below
        with open(cube_path, "w") as fh:
            fh.write(f"LUT_3D_SIZE {size}\n")
            for b in range(size):
                for g in range(size):
                    for r in range(size):
                        rgb = np.array([r, g, b], float) / (size - 1)
                        L = max(float(rgb @ np.array([0.2126, 0.7152, 0.0722])), 1e-4)
                        target = (1 - strength) * L + strength * float(
                            np.interp(L, np.linspace(0, 1, 256), lum_map))
                        out = np.clip(rgb * (target / L) + shift * strength * L, 0, 1)
                        fh.write(f"{out[0]:.5f} {out[1]:.5f} {out[2]:.5f}\n")
        return True
    except Exception:
        return False
