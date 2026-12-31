#!/usr/bin/env python3
"""Usage: python examples/style_copy_demo.py reference.mp4 normal.mp4 output.mp4 ["TITLE"]"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from nextgen_media_editor.style_copy import analyze_reference, render_style_copy


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    ref, normal, out = sys.argv[1], sys.argv[2], sys.argv[3]
    title = sys.argv[4] if len(sys.argv) > 4 else ""
    spec = analyze_reference(ref)
    print("StyleSpec:", json.dumps(spec, indent=2))
    render_style_copy(ref, normal, out, title=title, spec=spec)
    print("Done:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
