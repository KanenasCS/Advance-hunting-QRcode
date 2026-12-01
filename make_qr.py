"""Generate the harmless test QR codes for the Teams QR phishing PoC.

Every URL points to a harmless public page and carries the marker "qrpoc"
plus the test id, so each test message can be found in advanced hunting.

Usage:  python make_qr.py [output_folder]
Needs:  pip install segno pillow
"""
import sys
from pathlib import Path

import segno
from PIL import Image, ImageDraw, ImageFont

NEW_DOMAIN = "https://example.org/"            # reserved example domain, harmless
KNOWN_DOMAIN = "https://learn.microsoft.com/"  # a domain already linked in most tenants

TESTS = {
    "T1": NEW_DOMAIN,
    "T2": KNOWN_DOMAIN,
    "T3": NEW_DOMAIN,
    "T4": NEW_DOMAIN,
    "T5": NEW_DOMAIN,
    "T6": NEW_DOMAIN,   # embedded in a larger image
    "T7": NEW_DOMAIN,   # sent as a file attachment
    "T8": NEW_DOMAIN,   # sent by email
}


def url_for(test_id: str) -> str:
    return f"{TESTS[test_id]}?qrpoc={test_id}"


def plain_qr(test_id: str, out: Path) -> Path:
    path = out / f"qr-{test_id}.png"
    segno.make(url_for(test_id), error="m").save(str(path), scale=10, border=4)
    return path


def embedded_qr(test_id: str, out: Path) -> Path:
    """QR code placed inside a larger picture, clearly labelled as a test."""
    qr_path = out / f"_tmp-{test_id}.png"
    segno.make(url_for(test_id), error="m").save(str(qr_path), scale=7, border=4)
    qr = Image.open(qr_path).convert("RGB")
    card = Image.new("RGB", (1100, 620), "white")
    draw = ImageDraw.Draw(card)
    try:
        big = ImageFont.truetype("DejaVuSans-Bold.ttf", 40)
        small = ImageFont.truetype("DejaVuSans.ttf", 26)
    except OSError:
        big = small = ImageFont.load_default()
    draw.rectangle([0, 0, 1100, 90], fill=(0, 120, 212))
    draw.text((40, 22), "POC TEST IMAGE", font=big, fill="white")
    draw.text((40, 150), "Harmless QR code for a detection test.", font=small, fill="black")
    draw.text((40, 200), "It opens example.org.", font=small, fill="black")
    draw.text((40, 250), f"Test id: {test_id}", font=small, fill="black")
    card.paste(qr, (1100 - qr.width - 60, 90 + (530 - qr.height) // 2))
    path = out / f"qr-{test_id}-embedded.png"
    card.save(path)
    qr_path.unlink()
    return path


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "qr")
    out.mkdir(parents=True, exist_ok=True)
    for test_id in TESTS:
        path = embedded_qr(test_id, out) if test_id == "T6" else plain_qr(test_id, out)
        print(f"{path.name}\t{url_for(test_id)}")


if __name__ == "__main__":
    main()
