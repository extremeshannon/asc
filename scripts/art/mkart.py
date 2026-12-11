"""Crop the real art out of Shannon's approved ASC mockups into web assets.

Usage: python mkart.py <mockup_dir> <out_dir> [--sheet sheet.jpg]
Coordinates are in each mockup's own pixel space (x0, y0, x1, y1).
"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance

A = "ASC-002-02_Experience_Alternative_A.png"
B = "ASC-002-02_Experience_Alternative_B.png"
J1 = "ASC-004-01_Experienced_Jumpers_Approved.png"
J2 = "ASC-004-02_Visiting_Jumpers_Approved.png"
J3 = "ASC-004-03_Jump_Tickets_Pricing_Approved.png"
J4A = "ASC-004-04_Aircraft_Facilities_Approved_A.png"
J4B = "ASC-004-04_Aircraft_Facilities_Approved_B.png"
J4C = "ASC-004-04_Aircraft_Facilities_Approved_C.png"
J5 = "ASC-004-05_Manifest_Approved.png"
J6 = "ASC-004-06_Requirements_Approved.png"
J7 = "ASC-004-07_Coaching_Approved.png"
J8 = "ASC-004-08_Rules_Procedures_Approved.png"
J9 = "ASC-004-09_FAQs_Approved.png"

# name: (file, box, max upscale width or None)
CROPS = {
    # heroes (right-hand photo area only; the headline text lives on the left)
    "hero-tandem": (A, (640, 84, 1536, 486)),
    "hero-tandem-b": (B, (700, 84, 1536, 494)),
    "hero-jumpers": (J1, (700, 86, 1536, 456)),
    "hero-visiting": (J2, (640, 86, 1536, 444)),
    "hero-tickets": (J3, (720, 86, 1536, 454)),
    "hero-manifest": (J5, (540, 100, 1199, 296)),
    "hero-requirements": (J6, (760, 124, 1536, 320)),
    "hero-coaching": (J7, (712, 132, 1199, 376)),
    "hero-rules": (J8, (640, 86, 1536, 430)),
    "hero-faq": (J9, (0, 102, 548, 322)),
    # tandem steps (Alternative A)
    "step-arrive": (A, (342, 562, 586, 702)),
    "step-briefing": (A, (636, 556, 878, 702)),
    "step-plane": (A, (930, 556, 1192, 702)),
    "step-jump": (A, (1240, 556, 1510, 702)),
    "step-gear": (B, (630, 556, 904, 738)),
    "step-canopy": (B, (1228, 556, 1514, 738)),
    # jumpers hub cards
    "card-aircraft": (J1, (383, 542, 649, 680)),
    "card-tickets": (J1, (666, 542, 930, 680)),
    "card-coaching": (J1, (948, 542, 1221, 680)),
    "card-visiting": (J1, (1238, 542, 1508, 680)),
    # visiting cards
    "card-dz-info": (J2, (409, 535, 667, 678)),
    "card-currency": (J2, (684, 535, 947, 678)),
    "card-manifest": (J2, (964, 535, 1230, 678)),
    "card-local": (J2, (1247, 535, 1510, 678)),
    # tickets cards
    "tix-single": (J3, (386, 592, 568, 688)),
    "tix-group": (J3, (583, 592, 760, 688)),
    "tix-valley": (J3, (774, 592, 951, 688)),
    "tix-canopy": (J3, (965, 592, 1145, 688)),
    # facilities (aircraft page)
    "fac-hangar": (J4B, (666, 542, 932, 690)),
    "fac-gear": (J4A, (1237, 540, 1509, 690)),
    "fac-windsock": (J4A, (950, 540, 1222, 690)),
    "fac-packing": (J4C, (1235, 543, 1508, 688)),
    # rules cards
    "rule-general": (J8, (380, 520, 649, 670)),
    "rule-ops": (J8, (663, 520, 931, 670)),
    "rule-airspace": (J8, (946, 520, 1218, 670)),
    "rule-equipment": (J8, (1233, 520, 1507, 670)),
    # requirements panel art
    "req-currency": (J6, (530, 450, 730, 606)),
    "req-docs": (J6, (1033, 450, 1230, 606)),
    "req-gear": (J6, (22, 674, 220, 830)),
    "req-glance": (J6, (1033, 674, 1230, 830)),
    # coaching
    "coach-overview": (J7, (394, 486, 657, 658)),
    # faq sidebar
    "faq-denali": (J9, (21, 724, 313, 886)),
    # mountain bands (text-free strips)
    "band-mountains": (B, (0, 926, 1536, 1024)),
    "band-sunset": (J9, (0, 1090, 1199, 1202)),
    "band-peak-left": (J1, (0, 872, 380, 1024)),
}


def main():
    src = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    sheet = None
    if "--sheet" in sys.argv:
        sheet = sys.argv[sys.argv.index("--sheet") + 1]
    thumbs = []
    for name, (fname, box) in CROPS.items():
        im = Image.open(src / fname).convert("RGB").crop(box)
        w, h = im.size
        # Upscale small crops 2x with Lanczos plus a light unsharp mask so they hold up on retina.
        scale = 2 if w < 1000 else 1
        if scale > 1:
            im = im.resize((w * scale, h * scale), Image.LANCZOS)
            im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))
        im = ImageEnhance.Color(im).enhance(1.04)
        im.save(out / f"{name}.jpg", quality=84, optimize=True, progressive=True)
        t = im.copy()
        t.thumbnail((300, 170))
        thumbs.append((name, t))
        print(f"{name}.jpg {im.size}")
    if sheet:
        from PIL import ImageDraw
        cols = 5
        rows = (len(thumbs) + cols - 1) // cols
        S = Image.new("RGB", (cols * 310, rows * 195), (20, 20, 30))
        d = ImageDraw.Draw(S)
        for i, (n, t) in enumerate(thumbs):
            x, y = (i % cols) * 310 + 5, (i // cols) * 195 + 5
            S.paste(t, (x, y))
            d.text((x, y + 174), n, fill=(255, 200, 120))
        S.save(sheet, quality=80)


if __name__ == "__main__":
    main()
