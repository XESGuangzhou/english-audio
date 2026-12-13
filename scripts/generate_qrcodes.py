#!/usr/bin/env python3
"""Generate high-resolution QR codes with the Xueersi question mark emblem for all 22 audio URLs."""

import json
from pathlib import Path
import qrcode
from PIL import Image, ImageDraw

SITE_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = SITE_DIR / "catalog.json"
QMARK_PATH = SITE_DIR / "assets" / "xes-qmark.png"
QR_OUT_DIR = Path(r"c:\Users\Admin（无密码）\Desktop\音频二维码")


def make_qr_with_qmark(url: str, qmark_rgba: Image.Image, target_size: int = 800) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=16,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    qr_img = qr.make_image(fill_color="#1F2A3C", back_color="#FFFFFF").convert("RGBA")
    qr_img = qr_img.resize((target_size, target_size), Image.Resampling.NEAREST)

    # Center white rounded badge (22% of total image width -> safely under 5% area, H=30% recovery)
    badge_size = int(target_size * 0.22)
    badge_radius = int(badge_size * 0.24)
    bx0 = (target_size - badge_size) // 2
    by0 = (target_size - badge_size) // 2
    bx1 = bx0 + badge_size
    by1 = by0 + badge_size

    draw = ImageDraw.Draw(qr_img)
    # Outer white halo to cleanly separate modules
    halo = 6
    draw.rounded_rectangle(
        [bx0 - halo, by0 - halo, bx1 + halo, by1 + halo],
        radius=badge_radius + 4,
        fill=(255, 255, 255, 255),
    )
    # Subtle warm border around badge
    draw.rounded_rectangle(
        [bx0, by0, bx1, by1],
        radius=badge_radius,
        fill=(255, 255, 255, 255),
        outline=(236, 228, 216, 255),
        width=3,
    )

    # Paste Xueersi question mark icon cleanly centered inside the badge
    icon_size = int(badge_size * 0.84)
    icon_resized = qmark_rgba.resize((icon_size, icon_size), Image.Resampling.LANCZOS)
    ix = (target_size - icon_size) // 2
    iy = (target_size - icon_size) // 2
    qr_img.alpha_composite(icon_resized, (ix, iy))

    return qr_img.convert("RGB")


def main() -> None:
    QR_OUT_DIR.mkdir(parents=True, exist_ok=True)
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    qmark = Image.open(QMARK_PATH).convert("RGBA")

    for item in catalog["tracks"]:
        out_path = QR_OUT_DIR / f"{item['source_name']}.png"
        img = make_qr_with_qmark(item["url"], qmark)
        img.save(out_path, format="PNG", optimize=True)
        print(f"Generated: {out_path.name} -> {item['url']}")

    print(f"Done! {len(catalog['tracks'])} QR codes saved to {QR_OUT_DIR}")


if __name__ == "__main__":
    main()
