#!/usr/bin/env python3
"""Measure images so style rules get numbers instead of adjectives.

  measure.py set  <img>... --json stats.json   # per-image numbers + the set's range
  measure.py check <img>  --against stats.json  # PROBLEM line for each number outside the set's range
  measure.py selftest

Needs Pillow and NumPy. Every image is measured at 1080 px wide.
"""
import json, sys
import numpy as np
from PIL import Image, ImageFilter

WIDTH = 1080
METRICS = ["aspect", "dark_p1", "mid_p50", "light_p99", "chroma", "grain", "edge", "flat_share"]


def load(path):
    im = Image.open(path).convert("RGB")
    h = round(im.height * WIDTH / im.width)
    return im.resize((WIDTH, h), Image.LANCZOS)


def measure(im):
    rgb = np.asarray(im, dtype=np.float32)
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    # grain = noise left after a light blur, measured only where the image is otherwise flat
    blur = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(2)), dtype=np.float32)
    resid = lum - blur
    gy, gx = np.gradient(blur)
    grad = np.hypot(gx, gy)
    flat = grad < 2.0
    grain = float(resid[flat].std()) if flat.any() else float(resid.std())
    edge = float(np.percentile(np.hypot(*np.gradient(lum)), 99))  # how hard the sharpest edges are
    palette = im.quantize(colors=6, method=Image.Quantize.MEDIANCUT)
    counts = sorted(palette.getcolors(), reverse=True)
    pal = palette.getpalette()
    colors = [{"hex": "#%02x%02x%02x" % tuple(pal[i * 3:i * 3 + 3]),
               "share": round(c / lum.size, 3)} for c, i in counts]
    return {
        "aspect": round(im.width / im.height, 3),
        "dark_p1": round(float(np.percentile(lum, 1)), 1),
        "mid_p50": round(float(np.percentile(lum, 50)), 1),
        "light_p99": round(float(np.percentile(lum, 99)), 1),
        "chroma": round(float(chroma.mean()), 1),
        "grain": round(grain, 2),
        "edge": round(edge, 1),
        "flat_share": round(float(flat.mean()), 3),
        "colors": colors,
    }


def summarize(rows):
    out = {}
    for m in METRICS:
        v = np.array([r[m] for r in rows.values()])
        out[m] = {"min": float(v.min()), "p25": float(np.percentile(v, 25)),
                  "median": float(np.median(v)), "p75": float(np.percentile(v, 75)), "max": float(v.max())}
    return out


def check(row, summary, slack=0.10):
    problems = []
    for m in METRICS:
        lo, hi = summary[m]["min"], summary[m]["max"]
        pad = (hi - lo) * slack + 1e-6
        if not lo - pad <= row[m] <= hi + pad:
            problems.append(f"PROBLEM {m} = {row[m]} (set range {lo} to {hi})")
    return problems


def selftest():
    rng = np.random.default_rng(0)
    flat = Image.fromarray(np.full((800, 1080, 3), 40, np.uint8))
    noisy = Image.fromarray(np.clip(40 + rng.normal(0, 12, (800, 1080, 3)), 0, 255).astype(np.uint8))
    a, b = measure(flat), measure(noisy)
    assert a["grain"] < 0.5 < b["grain"], (a["grain"], b["grain"])
    assert a["mid_p50"] == 40.0
    s = summarize({"x": a, "y": a})
    assert not check(a, s) and any("grain" in p for p in check(b, s))
    print("selftest ok")


def main(argv):
    if not argv or argv[0] == "selftest":
        return selftest()
    cmd, rest = argv[0], argv[1:]
    if cmd == "set":
        out = rest[rest.index("--json") + 1] if "--json" in rest else None
        imgs = [p for p in rest if p != "--json" and p != out]
        rows = {p: measure(load(p)) for p in imgs}
        result = {"pieces": rows, "set": summarize(rows)}
        text = json.dumps(result, indent=1)
        if out:
            open(out, "w").write(text)
        print(json.dumps(result["set"], indent=1))
    elif cmd == "check":
        summary = json.load(open(rest[rest.index("--against") + 1]))["set"]
        row = measure(load(rest[0]))
        problems = check(row, summary)
        print("\n".join(problems) or "OK: every number is inside the set's range")
        sys.exit(1 if problems else 0)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
