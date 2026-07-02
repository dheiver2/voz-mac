"""
Gera o ícone VozMac.icns com um microfone estilizado em gradiente.
Requer: Pillow (pip install Pillow)
"""

import math
import os
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFilter

SIZES = [16, 32, 64, 128, 256, 512, 1024]


def draw_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size

    # ── fundo circular com gradiente ──────────────────────────────────────
    for i in range(s // 2, 0, -1):
        ratio = i / (s / 2)
        r = int(30 + (20) * ratio)
        g = int(10 + (5) * ratio)
        b = int(80 + (60) * ratio)
        alpha = 255
        d.ellipse(
            [s // 2 - i, s // 2 - i, s // 2 + i, s // 2 + i],
            fill=(r, g, b, alpha),
        )

    # ── microfone: corpo ──────────────────────────────────────────────────
    mx = s * 0.5
    body_w = s * 0.22
    body_h = s * 0.36
    body_top = s * 0.16
    body_bot = body_top + body_h
    rx = body_w / 2

    # sombra suave
    d.rounded_rectangle(
        [mx - rx + 2, body_top + 2, mx + rx + 2, body_bot + 2],
        radius=rx, fill=(0, 0, 0, 80)
    )
    # corpo branco
    d.rounded_rectangle(
        [mx - rx, body_top, mx + rx, body_bot],
        radius=rx, fill=(255, 255, 255, 240)
    )
    # linha central decorativa
    lw = max(1, int(s * 0.018))
    d.line([(mx, body_top + rx), (mx, body_bot - rx)], fill=(180, 160, 255, 180), width=lw)

    # ── arco de suporte ───────────────────────────────────────────────────
    arc_r = s * 0.26
    arc_cx = mx
    arc_cy = body_bot - s * 0.05
    arc_box = [arc_cx - arc_r, arc_cy - arc_r, arc_cx + arc_r, arc_cy + arc_r]
    arc_w = max(2, int(s * 0.04))
    d.arc(arc_box, start=0, end=180, fill=(255, 255, 255, 220), width=arc_w)

    # ── haste vertical ────────────────────────────────────────────────────
    haste_top = arc_cy
    haste_bot = s * 0.86
    d.line([(mx, haste_top), (mx, haste_bot)], fill=(255, 255, 255, 220), width=arc_w)

    # ── base ──────────────────────────────────────────────────────────────
    base_w = s * 0.32
    base_h = max(2, int(s * 0.04))
    d.rounded_rectangle(
        [mx - base_w / 2, haste_bot - base_h / 2,
         mx + base_w / 2, haste_bot + base_h / 2],
        radius=base_h / 2, fill=(255, 255, 255, 220)
    )

    # leve brilho no topo do fundo
    d.ellipse(
        [s * 0.22, s * 0.06, s * 0.68, s * 0.38],
        fill=(255, 255, 255, 18)
    )

    return img.filter(ImageFilter.SMOOTH_MORE)


def build_icns(out_path: str):
    iconset = out_path.replace(".icns", ".iconset")
    os.makedirs(iconset, exist_ok=True)

    for sz in SIZES:
        img = draw_icon(sz)
        img.save(os.path.join(iconset, f"icon_{sz}x{sz}.png"))
        if sz <= 512:
            img2 = draw_icon(sz * 2)
            img2.save(os.path.join(iconset, f"icon_{sz}x{sz}@2x.png"))

    subprocess.run(["iconutil", "-c", "icns", iconset, "-o", out_path], check=True)
    shutil.rmtree(iconset)
    print(f"✓ Ícone gerado: {out_path}")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    build_icns(os.path.join(here, "VozMac.icns"))
