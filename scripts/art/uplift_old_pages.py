"""Move the older ASC pages onto the art-hero look and one navigation (2026-12-11)."""
import re, sys, pathlib
SITE = pathlib.Path(sys.argv[1])
A = "/site-assets/art/"
# page: (image, w, h, object-position, banner?)
MAP = {
 "about": ("hero-about.jpg", 1824, 680, "62% 50%", False),
 "asp": ("hero-asp.jpg", 1424, 604, "60% 50%", False),
 "contact": ("hero-contact.jpg", 1542, 600, "62% 50%", False),
 "faq": ("hero-asp-selfie.jpg", 1632, 712, "60% 45%", False),
 "prices": ("hero-pricing.jpg", 1832, 604, "60% 45%", False),
 "booking": ("hero-booking.jpg", 1792, 604, "60% 45%", False),
 "services": ("hero-team.jpg", 1542, 432, "55% 50%", False),
 "freefall": ("hero-tandem.jpg", 1792, 804, "60% 45%", False),
 "canopy-ride": ("banner-activities.jpg", 1744, 288, "50% 50%", True),
 "tandem-exit": ("fleet-n4794f.jpg", 1600, 1000, "50% 55%", False),
 "learn-to-skydive": ("hero-learn.jpg", 1632, 736, "60% 45%", False),
 "visitors/index": ("hero-tandem-solo.jpg", 1118, 496, "50% 35%", False),
 "visitors/first-time": ("banner-first.jpg", 1360, 256, "50% 40%", True),
 "visitors/getting-here": ("hero-team.jpg", 1542, 432, "55% 50%", True),
 "visitors/on-site": ("banner-onsite.jpg", 1552, 210, "50% 40%", True),
 "visitors/lodging": ("banner-lodging.jpg", 1352, 264, "50% 50%", True),
 "visitors/activities": ("banner-activities.jpg", 1744, 288, "50% 50%", True),
 "visitors/faq": ("banner-faq.jpg", 1360, 260, "50% 50%", True),
 "visitors/weather": ("banner-weather.jpg", 1624, 280, "60% 50%", True),
 "visitors/resources": ("banner-resources.jpg", 1624, 280, "50% 50%", True),
 "visitors/safety": ("banner-safety.jpg", 1360, 300, "50% 40%", True),
}
HERO = re.compile(r'<section class="ps-hero[^"]*" aria-labelledby="hero-title" style="--hero-pos: [^"]*">\s*'
                  r'<div class="ps-hero__media"><img src="[^"]*" alt="([^"]*)"[^>]*></div>')
for slug, (img, w, h, pos, banner) in MAP.items():
    f = SITE / f"{slug}.html"
    s = f.read_text(encoding="utf-8")
    cls = "ps-hero ps-hero--art" + (" ps-hero--banner" if banner else "")
    new, n = HERO.subn(lambda m: f'<section class="{cls}" aria-labelledby="hero-title" style="--hero-pos: {pos}">\n'
                       f'  <div class="ps-hero__bg" aria-hidden="true"></div>\n'
                       f'  <div class="ps-hero__media"><img src="{A}{img}" alt="{m.group(1)}" width="{w}" height="{h}" fetchpriority="high"></div>', s, count=1)
    assert n == 1, slug
    if "ps-hero__swoosh" not in new:
        new = new.replace("</h1>", '</h1>\n      <span class="ps-hero__swoosh" aria-hidden="true"></span>', 1)
    new = new.replace('    <!--# include virtual="/partials/visitor-nav.html" -->\n', "")
    new = new.replace('<section class="ps-cta" ', '<section class="ps-cta ps-cta--art" ')
    if slug.startswith("visitors/") and slug != "visitors/index" and "more-visitors" not in new:
        new = new.replace('<div class="ps-mountains">', '<!--# include virtual="/partials/more-visitors.html" -->\n<div class="ps-mountains">', 1)
    f.write_text(new, encoding="utf-8")
    print("ok", slug)
