#!/usr/bin/env python3
"""產生 PWA PNG 圖示（192 / 512 / maskable / apple-touch）：棕底奶油色肉球。

GitHub 上只存文字檔，PNG 由 GitHub Actions 部署時在這裡產生；
本機要預覽圖示時跑：pip install pillow && python3 scripts/make_icons.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "icons"
BG = (124, 74, 45)       # #7c4a2d
CREAM = (250, 246, 240)  # #faf6f0


def draw(size: int, maskable: bool = False) -> Image.Image:
    scale = 2
    canvas = 512 * scale
    img = Image.new("RGB", (canvas, canvas), BG)
    d = ImageDraw.Draw(img)
    pad = 0.16 if maskable else 0.0

    def x(v: float) -> float:
        return (pad + (v / 512) * (1 - 2 * pad)) * canvas

    def y(v: float) -> float:
        return (pad + (v / 512) * (1 - 2 * pad)) * canvas

    def ellipse(cx, cy, rx, ry):
        d.ellipse([x(cx - rx), y(cy - ry), x(cx + rx), y(cy + ry)], fill=CREAM)

    ellipse(256, 330, 105, 82)   # 主掌墊
    ellipse(128, 238, 42, 58)    # 趾墊
    ellipse(212, 188, 44, 62)
    ellipse(302, 188, 44, 62)
    ellipse(386, 238, 42, 58)
    return img.resize((size, size), Image.LANCZOS)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    draw(192).save(OUT / "icon-192.png")
    draw(512).save(OUT / "icon-512.png")
    draw(512, maskable=True).save(OUT / "icon-maskable-512.png")
    draw(180).save(OUT / "apple-touch-icon.png")
    print("icons written to", OUT)


if __name__ == "__main__":
    main()
