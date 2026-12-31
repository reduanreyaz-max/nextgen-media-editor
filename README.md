# 🎬 NextGen Media Editor

**Reference-video style-copy editing skill — give any AI this skill, and it learns to edit like a viral editor.**

**রেফারেন্স ভিডিওর স্টাইল কপি করে এডিট করার স্কিল — যেকোনো AI-কে এই স্কিলটা দিলেই সে ভাইরাল এডিটরের মতো এডিট করা শিখে যাবে।**

---

## 💛 Why this exists / কেন এই রিপো

This project was born from hardship. Learning viral video editing the hard way — dark color grading, faces cut off at the edge of the frame, missed zoom moments, renders that looked nothing like the reference — took many failed attempts.

So this repository gives it all away for free: **the complete skill, every lesson, every mistake and its fix**, so nobody else has to go through the same struggle. Give `SKILL.md` to any AI agent — Claude, Codex, or any other — and it should learn everything needed to do reference-style editing properly.

এই প্রজেক্টের জন্ম কষ্ট থেকে। ভাইরাল ভিডিও এডিট শিখতে গিয়ে অনেকবার ব্যর্থ হতে হয়েছে — অন্ধকার কালার গ্রেডিং, মুখ ফ্রেমের বাইরে চলে যাওয়া, জুমের মুহূর্ত মিস করা, রেফারেন্সের সাথে না মেলা রেন্ডার।

তাই সবকিছু ফ্রিতে দিয়ে দেওয়া হলো: **পুরো স্কিল, প্রতিটা শিক্ষা, প্রতিটা ভুল আর তার সমাধান** — যেন আর কাউকে একই কষ্ট করতে না হয়। যেকোনো AI এজেন্টকে (Claude, Codex বা অন্য যেকোনো) `SKILL.md` দিলেই সে রেফারেন্স-স্টাইল এডিট ঠিকমতো করা শিখে যাবে ইনশাআল্লাহ।

---

## ✨ What it does / কী করে

Give it two videos:

1. **Reference video** — the viral edit whose style you love
2. **Normal video** — your raw footage

It analyzes the reference into a **StyleSpec** (cut pace, beat/BPM, color, brightness, aspect) and renders your footage in that style:

- 📐 9:16 vertical crop with **face-tracking** (face centered, fully in frame, headroom)
- 🎵 **Beat-synced cuts** quantized to the reference tempo
- 🐢 **Slow-mo + speed ramps**, peak-moment detection
- 🔍 **Punch zoom-ins**, full zoom close-up at the peak/shot moment
- 🎨 **Real color grading** — histogram-matching LUT from the reference, with a **brightness floor** so it never goes too dark
- ⚡ White-flash transitions, big hook text
- 🥁 Generated beat audio — **never copies the reference's copyrighted music**

দুইটা ভিডিও দিন: একটা রেফারেন্স (যার স্টাইল পছন্দ), একটা আপনার সাধারণ ভিডিও। বাকিটা এই স্কিল করবে — মুখ মাঝখানে রেখে ক্রপ, বিটে কাট, স্লো-মো, জুম, কালার গ্রেডিং, সব।

**Honest promise:** style-match, not a photocopy. Expect roughly 65–85% closeness on pace, grade, zoom and framing. Hand-made VFX and complex After Effects work cannot be auto-copied.

**সৎ কথা:** হুবহু কপি না, স্টাইল মিলিয়ে এডিট। গতি, রং, জুম, ফ্রেমিংয়ে প্রায় ৬৫–৮৫% মিল আশা করুন।

---

## 🚀 Quick start

Requirements: Python 3.10+, FFmpeg/ffprobe on PATH.

```bash
git clone https://github.com/reduanreyaz-max/nextgen-media-editor.git
cd nextgen-media-editor
pip install -r requirements.txt
python examples/style_copy_demo.py reference.mp4 normal.mp4 output.mp4 "MY TITLE"
```

Or in your own code:

```python
from nextgen_media_editor.style_copy import analyze_reference, render_style_copy

spec = analyze_reference("reference.mp4")   # StyleSpec dict
render_style_copy("reference.mp4", "normal.mp4", "output.mp4", title="GOAL!")
```

Optional face tracking uses OpenCV + the YuNet model
(`face_detection_yunet_2023mar.onnx`, from the OpenCV Zoo) placed in
`nextgen_media_editor/assets/`. Without it, the pipeline falls back to
motion/saliency centering.

---

## 🤖 Use as an AI skill

Copy [`SKILL.md`](SKILL.md) into your AI agent's skills folder (Claude Code,
Codex, or any agent that reads skill files). It is fully self-contained:
workflow, analysis steps, grading rules, every known mistake and fix,
self-check/iterate rule, copyright warnings, and limits.

`SKILL.md` ফাইলটা আপনার AI এজেন্টের স্কিল ফোল্ডারে রাখুন — ভিতরে সব শেখানো আছে।

---


## 🧩 Skill library

- `SKILL.md` — core reference style-copy skill (any AI)
- `skills/reference-library/REFERENCES.md` — six measured references
- **All viral edit types** (each `skills/<type>/SKILL.md`): ai-effects-edit, anime-edit, before-after-edit, birthday-edit, caption-style, cc-color-presets, css-html-motion, fan-edit, football-montage, gaming-edit, headbop-edit, islamic-edit, kinetic-typography, logo-animation, loop-edit, lyric-video, meme-edit, motion-graphics, movie-clip-edit, news-edit, panel-montage, phonk-edit, podcast-clip, product-ad, real-estate-edit, reference-library, shake-zoom-edit, tech-listicle-edit, template-edit, tutorial-edit, velocity-edit, vlog-edit, wedding-edit

## 🗺️ Roadmap

- [ ] Caption style copy (word-by-word karaoke, WhisperX)
- [ ] Transition library (whip, zoom blur, glitch)
- [ ] Ball/object-specific tracking
- [ ] Preview-before-approve flow
- [ ] Motion graphics templates (kinetic typography, lyric video, logo animation)
- [ ] Topic → full video generation mode

## ⚠️ Copyright note

Never copy the reference video's music, footage, or fonts. Copy only the
*style*: tempo, cut pace, color, framing. This pipeline generates its own
beat for exactly this reason.

রেফারেন্সের গান/ফুটেজ কপি করবেন না — শুধু স্টাইলটা নিন।

## 📄 License

MIT — free for everyone, forever. সবার জন্য ফ্রি, চিরদিনের জন্য। 💛

- 🥁 `skills/beat-sync/` — #1 skill: 100/100 beat synchronization
