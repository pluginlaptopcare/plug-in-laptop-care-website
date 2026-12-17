#!/usr/bin/env python3
"""Builds the Plug In Laptop Care website into the docs/ folder.

Edit the text in content/*.json (business.json holds phone, address and hours),
then run:  python3 build.py
Nothing needs installing: it uses only Python's standard library.
"""
import html
import json
import shutil
import urllib.parse
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
LANGS = ["en", "gu", "hi"]
LANG_SHORT = {"en": "EN", "gu": "ગુજ", "hi": "हिं"}
FONTS = {
    "en": "family=Plus+Jakarta+Sans:wght@400;600;700;800",
    "gu": "family=Noto+Sans+Gujarati:wght@400;600;700;800&family=Plus+Jakarta+Sans:wght@700;800",
    "hi": "family=Noto+Sans+Devanagari:wght@400;600;700;800&family=Plus+Jakarta+Sans:wght@700;800",
}
HOME_SERVICES = ["motherboard", "screen", "ssd", "refurb"]
ALL_SERVICES = ["motherboard", "diagnosis", "screen", "keyboard", "battery", "ssd",
                "windows", "antivirus", "cleaning", "desktop", "refurb", "pickup"]
PAGES = {"home": "", "services": "services.html"}

B = json.loads((ROOT / "content" / "business.json").read_text("utf-8"))
T = {l: json.loads((ROOT / "content" / f"{l}.json").read_text("utf-8")) for l in LANGS}
e = html.escape

ICON_PATHS = {
    "motherboard": '<rect x="7" y="7" width="10" height="10" rx="1.5"/><rect x="10" y="10" width="4" height="4"/><path d="M9.5 3v4M14.5 3v4M9.5 17v4M14.5 17v4M3 9.5h4M3 14.5h4M17 9.5h4M17 14.5h4"/>',
    "diagnosis": '<circle cx="11" cy="11" r="6.5"/><path d="M20.5 20.5 16 16"/>',
    "screen": '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M8 20h8M12 16v4M13.5 6.5l-2 3 3 1-2 3"/>',
    "keyboard": '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/>',
    "battery": '<rect x="2" y="7" width="17" height="10" rx="2"/><path d="M22 11v2M11 9l-2.5 3h4L10 15"/>',
    "ssd": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 9h7M7 12.5h4"/><circle cx="17" cy="15" r="1"/>',
    "windows": '<path d="M3 5.6 10.5 4.5v7H3zM12.5 4.2 21 3v8.5h-8.5zM3 13.5h7.5v7L3 19.4zM12.5 13.5H21V21l-8.5-1.2z"/>',
    "antivirus": '<path d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6z"/><path d="m9 12 2 2 4-4"/>',
    "cleaning": '<path d="M11 3l1.8 4.7 4.7 1.8-4.7 1.8L11 16l-1.8-4.7-4.7-1.8 4.7-1.8zM18.5 14l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/>',
    "desktop": '<rect x="2" y="4" width="14" height="10" rx="1.5"/><path d="M6 19h6M9 14v5"/><rect x="18" y="4" width="4" height="15" rx="1"/>',
    "refurb": '<rect x="4" y="5" width="16" height="10" rx="1.5"/><path d="M2 19h20l-2-4M4 15l-2 4M9.5 10l2 2 3.5-3.5"/>',
    "pickup": '<path d="M2 6h11v10H2zM13 9h4l4 4v3h-8"/><circle cx="6.5" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
    "phone": '<path d="M5 4h3.5l2 5-2.5 1.5a11 11 0 0 0 5.5 5.5L15 13.5l5 2V19a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "whatsapp": '<path d="M4 20.5l1.4-4.1A8.5 8.5 0 1 1 8.6 19.3z"/><path d="M9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.6-2-1-1 .8a5 5 0 0 1-2.2-2.2l.8-1-1-2z"/>',
    "pin": '<path d="M12 21s-7-6.3-7-11a7 7 0 0 1 14 0c0 4.7-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "plug": '<path d="M9 3v4M15 3v4M7 7h10v4a5 5 0 0 1-10 0zM12 16v5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "open": '<circle cx="12" cy="12" r="9"/><path d="M8 12h8M12 8v8"/>',
}
HL_ICONS = ["motherboard", "pickup", "refurb", "clock"]


def icon(name):
    return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">{ICON_PATHS[name]}</svg>'


HERO_ART = """<svg viewBox="0 0 320 240" aria-hidden="true">
<circle cx="268" cy="44" r="34" fill="#2b5ee6"/><circle cx="40" cy="206" r="46" fill="#2b5ee6"/>
<rect x="80" y="48" width="160" height="110" rx="8" fill="#0b1b3f"/><rect x="90" y="58" width="140" height="90" rx="3" fill="#dbeafe"/>
<g stroke="#1e3a8a" stroke-width="3"><path d="M145 75v7M155 75v7M165 75v7M175 75v7M145 122v7M155 122v7M165 122v7M175 122v7M128 92h7M128 102h7M128 112h7M185 92h7M185 102h7M185 112h7"/></g>
<rect x="135" y="82" width="50" height="40" rx="4" fill="#1e3a8a"/><rect x="148" y="94" width="24" height="16" rx="2" fill="#3b82f6"/>
<circle cx="212" cy="76" r="12" fill="#22c55e"/><path d="M206 76l4 4 8-8" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>
<path d="M60 158h200l16 22H44z" fill="#bfdbfe"/><rect x="140" y="163" width="40" height="5" rx="2" fill="#93c5fd"/>
<g transform="rotate(-35 262 140)"><rect x="255" y="96" width="14" height="40" rx="5" fill="#f97316"/><rect x="259.5" y="136" width="5" height="42" fill="#e2e8f0"/></g>
</svg>"""


def href(frm, to, page):
    """Relative link from a page in language `frm` to `page` in language `to`."""
    base = "" if frm == "en" else "../"
    d = "" if to == "en" else f"{to}/"
    return (base + d + PAGES[page]) or "./"


def absolute(lang, page):
    site = B["site_url"].rstrip("/")
    d = "" if lang == "en" else f"{lang}/"
    return f"{site}/{d}{PAGES[page]}"


def wa_link(t):
    return f"https://wa.me/{B['whatsapp']}?text={urllib.parse.quote(t['wa_text'])}"


def tel():
    return f"tel:{B['phone']}"


def maps_dir():
    return "https://www.google.com/maps/dir/?api=1&destination=" + urllib.parse.quote(B["maps_query"])


def maps_embed():
    return "https://www.google.com/maps?output=embed&q=" + urllib.parse.quote(B["maps_query"])


def json_ld(lang):
    day = {"Mo": "Monday", "Tu": "Tuesday", "We": "Wednesday", "Th": "Thursday",
           "Fr": "Friday", "Sa": "Saturday", "Su": "Sunday"}
    groups = {}
    for d, slots in B["hours"].items():
        for o, c in slots:
            groups.setdefault((o, c), []).append(day[d])
    data = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": B["name"],
        "description": T[lang]["home_desc"],
        "telephone": B["phone"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": B["street"],
            "addressLocality": B["city"],
            "addressRegion": B["region"],
            "postalCode": B["postcode"],
            "addressCountry": B["country"],
        },
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": days, "opens": o, "closes": c}
            for (o, c), days in groups.items()
        ],
        "sameAs": [B["instagram"], B["google_profile"]],
        "areaServed": B["city"],
    }
    if B["site_url"]:
        data["url"] = absolute(lang, "home")
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def head(lang, page):
    t = T[lang]
    title, desc = t[f"{page}_title"], t[f"{page}_desc"]
    asset = "" if lang == "en" else "../"
    seo = ""
    if B["site_url"]:
        seo += f'<link rel="canonical" href="{e(absolute(lang, page))}">\n'
        for l in LANGS:
            seo += f'<link rel="alternate" hreflang="{l}" href="{e(absolute(l, page))}">\n'
        seo += f'<link rel="alternate" hreflang="x-default" href="{e(absolute("en", page))}">\n'
        seo += f'<meta property="og:url" content="{e(absolute(lang, page))}">\n'
    ld = f'<script type="application/ld+json">{json_ld(lang)}</script>\n' if page == "home" else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#1d4ed8">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:locale" content="{t['locale']}">
{seo}<link rel="icon" href="{asset}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{FONTS[lang]}&display=swap">
<link rel="stylesheet" href="{asset}assets/style.css">
{ld}</head>
<body>
"""


CUR = ' aria-current="true"'


def header(lang, page):
    t = T[lang]
    cur = lambda p: ' aria-current="page"' if p == page else ""
    langs = "".join(
        f'<a href="{href(lang, l, page)}" lang="{l}" hreflang="{l}" title="{e(T[l]["lang_name"])}"'
        f'{CUR if l == lang else ""}>{LANG_SHORT[l]}</a>'
        for l in LANGS)
    return f"""<a class="skip" href="#main">{e(t['skip'])}</a>
<header class="top"><div class="wrap bar">
<a class="brand" href="{href(lang, lang, 'home')}"><span class="logo">{icon('plug')}</span><span>Plug In <b>Laptop Care</b></span></a>
<nav class="menu" aria-label="Main"><a href="{href(lang, lang, 'home')}"{cur('home')}>{e(t['nav']['home'])}</a><a href="{href(lang, lang, 'services')}"{cur('services')}>{e(t['nav']['services'])}</a><a href="#contact">{e(t['nav']['contact'])}</a></nav>
<nav class="langs" aria-label="Language">{langs}</nav>
</div></header>
<main id="main">
"""


def buttons(t, light=False):
    cls = "light" if light else "pri"
    return (f'<div class="btns"><a class="btn {cls}" href="{tel()}">{icon("phone")}{e(t["call"])}</a>'
            f'<a class="btn wa" href="{e(wa_link(t))}">{icon("whatsapp")}{e(t["whatsapp"])}</a></div>')


def status_attr(t):
    return (f'data-status data-hours="{e(json.dumps(B["hours"]))}" '
            f'data-open="{e(t["open_now"])}" data-closed="{e(t["closed_now"])}" hidden')


def card(t, key, feat=False):
    s = t["services"][key]
    return (f'<article class="card{" feat" if feat else ""}"><span class="badge">{icon(key)}</span>'
            f'<h3>{e(s["t"])}</h3><p>{e(s["d"])}</p></article>')


def hours_table(t):
    rows = "".join(f"<tr><td>{e(d)}</td><td>{'<br>'.join(e(x) for x in h.split(', '))}</td></tr>"
                   for d, h in t["hours_rows"])
    return f'<table class="hours">{rows}</table>'


def footer(lang):
    t = T[lang]
    return f"""</main>
<footer class="foot"><div class="wrap">
<div class="foot-g">
<div><strong>{e(B['name'])}</strong><p>{e(t['footer_note'])}</p><p>{e(t['address'])}</p></div>
<div><strong>{e(t['nav']['contact'])}</strong><ul>
<li>{e(t['phone_label'])}: <a href="{tel()}">{e(B['phone_display'])}</a></li>
<li>{e(t['whatsapp_label'])}: <a href="{e(wa_link(t))}">{e(B['whatsapp_display'])}</a></li>
</ul></div>
<div><strong>{e(t['nav']['services'])}</strong><ul>
<li><a href="{href(lang, lang, 'services')}">{e(t['nav']['services'])}</a></li>
<li><a href="{e(B['google_profile'])}" rel="noopener">{e(t['google'])}</a></li>
<li><a href="{e(B['instagram'])}" rel="noopener">{e(t['instagram'])}</a></li>
</ul></div>
</div>
<p class="copy">© {date.today().year} {e(B['name'])}, {e(B['city'])}</p>
</div></footer>
<div class="mbar"><a class="btn pri" href="{tel()}">{icon('phone')}{e(t['phone_label'])}</a><a class="btn wa" href="{e(wa_link(t))}">{icon('whatsapp')}WhatsApp</a></div>
<script src="{'' if lang == 'en' else '../'}assets/site.js" defer></script>
</body>
</html>
"""


def home(lang):
    t = T[lang]
    hl = "".join(f'<div><span class="badge">{icon(i)}</span><p><strong>{e(h["t"])}</strong><span>{e(h["d"])}</span></p></div>'
                 for i, h in zip(HL_ICONS, t["highlights"]))
    checks = "".join(f"<li>{icon('check')}<span>{e(x)}</span></li>" for x in t["reviews_list"])
    return head(lang, "home") + header(lang, "home") + f"""
<section class="hero"><div class="wrap hero-g">
<div>
<a class="pill" href="{e(B['google_profile'])}" rel="noopener"><span class="star">★</span>{e(t['rating'])}</a>
<h1>{e(t['hero_h1'])}</h1>
<p class="lead">{e(t['hero_p'])}</p>
{buttons(t, light=True)}
<p class="loc"><span>{icon('pin')}{e(t['loc_line'])}</span><span class="status" {status_attr(t)}></span></p>
</div>
<div class="hero-art">{HERO_ART}</div>
</div></section>

<section class="strip"><div class="wrap hl">{hl}</div></section>

<section><div class="wrap">
<div class="head"><h2>{e(t['services_h2'])}</h2><a class="btn ghost" href="{href(lang, lang, 'services')}">{e(t['services_more'])}{icon('arrow')}</a></div>
<div class="cards">{''.join(card(t, k, i == 0) for i, k in enumerate(HOME_SERVICES))}</div>
</div></section>

<section class="reviews"><div class="wrap rev-g">
<div><h2>{e(t['reviews_h2'])}</h2><p class="score">4.9<small>★</small></p><p>{e(t['rating'])}</p>
<a class="btn ghost" href="{e(B['google_profile'])}" rel="noopener">{e(t['reviews_link'])}{icon('arrow')}</a></div>
<div><p>{e(t['reviews_intro'])}</p><ul class="checks">{checks}</ul></div>
</div></section>

<section id="contact"><div class="wrap visit-g">
<div>
<h2>{e(t['visit_h2'])}</h2>
<div class="info">
<div><span class="badge">{icon('pin')}</span><div><strong>{e(t['address_label'])}</strong><div class="v">{e(t['address'])}</div></div></div>
<div><span class="badge">{icon('clock')}</span><div><strong>{e(t['hours_label'])}</strong><div class="v">{hours_table(t)}</div></div></div>
<div><span class="badge">{icon('phone')}</span><div><strong>{e(t['phone_label'])}</strong><div class="v"><a href="{tel()}">{e(B['phone_display'])}</a></div></div></div>
<div><span class="badge">{icon('whatsapp')}</span><div><strong>{e(t['whatsapp_label'])}</strong><div class="v"><a href="{e(wa_link(t))}">{e(B['whatsapp_display'])}</a></div></div></div>
</div>
<div class="btns"><a class="btn pri" href="{e(maps_dir())}" rel="noopener">{icon('pin')}{e(t['directions'])}</a></div>
</div>
<iframe class="map" title="{e(t['map_title'])}" src="{e(maps_embed())}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
</div></section>
""" + footer(lang)


def services(lang):
    t = T[lang]
    steps = "".join(f"<li>{e(s)}</li>" for s in t["steps"])
    return head(lang, "services") + header(lang, "services") + f"""
<section class="page-hero"><div class="wrap">
<h1>{e(t['svc_h1'])}</h1>
<p>{e(t['svc_intro'])}</p>
{buttons(t, light=True)}
</div></section>

<section><div class="wrap">
<div class="cards">{''.join(card(t, k, k == 'motherboard') for k in ALL_SERVICES)}</div>
</div></section>

<section class="reviews"><div class="wrap">
<h2>{e(t['steps_h2'])}</h2>
<ol class="steps">{steps}</ol>
</div></section>

<section class="cta" id="contact"><div class="wrap">
<h2>{e(t['cta_h2'])}</h2>
<p>{e(t['cta_p'])}</p>
{buttons(t, light=True)}
<p class="meta">{e(t['address'])}</p>
</div></section>
""" + footer(lang)


def favicon():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="6" fill="#1d4ed8"/>'
            '<g fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" transform="translate(2.4 2.4) scale(.8)">'
            f'{ICON_PATHS["plug"]}</g></svg>\n')


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    shutil.copy(ROOT / "src" / "style.css", OUT / "assets" / "style.css")
    shutil.copy(ROOT / "src" / "site.js", OUT / "assets" / "site.js")
    (OUT / "assets" / "favicon.svg").write_text(favicon(), "utf-8")
    for lang in LANGS:
        d = OUT if lang == "en" else OUT / lang
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(home(lang), "utf-8")
        (d / "services.html").write_text(services(lang), "utf-8")
    (OUT / ".nojekyll").write_text("", "utf-8")
    robots = "User-agent: *\nAllow: /\n"
    if B["site_url"]:
        urls = "".join(f"  <url><loc>{e(absolute(l, p))}</loc></url>\n" for l in LANGS for p in PAGES)
        (OUT / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + urls + "</urlset>\n", "utf-8")
        robots += f"Sitemap: {B['site_url'].rstrip('/')}/sitemap.xml\n"
    (OUT / "robots.txt").write_text(robots, "utf-8")
    print(f"Built {len(LANGS) * len(PAGES)} pages into {OUT}")


if __name__ == "__main__":
    main()
