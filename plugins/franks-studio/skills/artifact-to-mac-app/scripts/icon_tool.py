#!/usr/bin/env python3
"""Preview and export macOS-style app icons drawn as SVG.

  icon_tool.py sheet a.svg b.svg ... -o sheet.png
      One row per SVG: 256 / 128 / 64 px, 32 and 16 px (rendered at that size,
      then enlarged with nearest-neighbour so you see the real pixels), and a
      grayscale check, on a light and a dark backdrop. Use it to compare
      concepts and to check small-size legibility.

  icon_tool.py export icon.svg -o icon.png [--size 512]
      Renders the final PNG, quantizes it to stay under the desktop API's
      256 KB limit, and writes icon.png plus icon.dataurl.txt (the
      data:image/png;base64,... string to paste into the page).

Needs rsvg-convert (librsvg) and Pillow.
"""
import argparse, base64, io, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageOps

LIMIT = 256 * 1024 - 1024  # stay safely under 256 KB


def render(svg, size):
    if not shutil.which("rsvg-convert"):
        sys.exit("rsvg-convert not found: apt-get install librsvg2-bin")
    out = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), svg],
                         check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(out)).convert("RGBA")


def on(bg, img):
    base = Image.new("RGBA", img.size, bg)
    base.alpha_composite(img)
    return base


def sheet(svgs, out):
    cell, pad, label_h = 256, 24, 28
    cols = [("256", 256, 1), ("128", 128, 1), ("64", 64, 1), ("32 (x4)", 32, 4),
            ("16 (x8)", 16, 8), ("gray 128", 128, 1)]
    backs = [(236, 236, 236, 255), (30, 30, 30, 255)]
    w = pad + len(cols) * (cell + pad)
    h = label_h + len(svgs) * len(backs) * (cell + pad + label_h)
    page = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(page)
    y = label_h
    for svg in svgs:
        for bg in backs:
            d.text((pad, y - 20), f"{os.path.basename(svg)}  on {'light' if bg[0] > 128 else 'dark'}",
                   fill=(0, 0, 0, 255))
            x = pad
            for name, size, scale in cols:
                img = render(svg, size)
                if name.startswith("gray"):
                    a = img.getchannel("A")
                    img = ImageOps.grayscale(img).convert("RGBA")
                    img.putalpha(a)
                img = on(bg, img)
                if scale > 1:
                    img = img.resize((size * scale, size * scale), Image.NEAREST)
                cx = x + (cell - img.width) // 2
                cy = y + (cell - img.height) // 2
                page.alpha_composite(img, (cx, cy))
                d.text((x, y + cell + 2), name, fill=(120, 120, 120, 255))
                x += cell + pad
            y += cell + pad + label_h
    page.convert("RGB").save(out)
    print(out)


def encode(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def export(svg, out, size):
    for s in (size, 384, 256):
        if s > size:
            continue
        img = render(svg, s)
        data = encode(img)
        if len(data) > LIMIT:
            data = encode(img.quantize(256, method=Image.Quantize.FASTOCTREE))
        if len(data) <= LIMIT:
            break
    else:
        sys.exit("icon still over 256 KB at 256 px: simplify the artwork")
    with open(out, "wb") as f:
        f.write(data)
    url = "data:image/png;base64," + base64.b64encode(data).decode()
    txt = os.path.splitext(out)[0] + ".dataurl.txt"
    with open(txt, "w") as f:
        f.write(url)
    print(f"{out}: {s}px, {len(data) // 1024} KB; data URL in {txt} ({len(url) // 1024} KB of text)")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("sheet"); a.add_argument("svgs", nargs="+"); a.add_argument("-o", required=True)
    b = sub.add_parser("export"); b.add_argument("svg"); b.add_argument("-o", required=True)
    b.add_argument("--size", type=int, default=512)
    args = p.parse_args()
    if args.cmd == "sheet":
        sheet(args.svgs, args.o)
    else:
        export(args.svg, args.o, args.size)
