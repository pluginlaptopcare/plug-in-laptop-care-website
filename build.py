#!/usr/bin/env python3
"""Builds the Plug In Laptop Care website into the docs/ folder.

Edit the text in content/*.json (business.json holds phone, address and hours),
then run:  python3 build.py   (on Windows: py build.py)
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
    "en": "family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Sora:wght@600;700;800",
    "gu": "family=Noto+Sans+Gujarati:wght@400;500;600;700;800&family=Sora:wght@600;700;800",
    "hi": "family=Noto+Sans+Devanagari:wght@400;500;600;700;800&family=Sora:wght@600;700;800",
}
# Bento layout: (service, size). size: big = 2x2, wide = 2x1, "" = 1x1
HOME_BENTO = [("motherboard", "big"), ("screen", "wide"), ("ssd", ""), ("refurb", ""),
              ("keyboard", ""), ("battery", ""), ("cleaning", ""), ("windows", "")]
ALL_BENTO = [("motherboard", "big"), ("screen", "wide"), ("ssd", ""), ("refurb", ""),
             ("diagnosis", ""), ("keyboard", ""), ("battery", ""), ("windows", ""),
             ("antivirus", ""), ("cleaning", ""), ("desktop", "wide")]
MARQUEE = ["motherboard", "ssd", "screen", "keyboard", "battery", "windows", "antivirus", "cleaning", "desktop", "refurb"]
HOURS_ROW_DAYS = ["Mo Tu Th Fr Sa Su", "We"]  # which days each row in "hours_rows" covers
PAGES = {"home": "", "services": "services.html"}
# Put the shop logo in src/ as logo.svg, logo.png, logo.webp or logo.jpg and it is used automatically.
LOGO = next((p for p in (ROOT / "src" / f"logo.{x}" for x in ("svg", "png", "webp", "jpg")) if p.exists()), None)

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
    "x": '<path d="M7 7l10 10M17 7 7 17"/>',
    "plug": '<path d="M9 3v4M15 3v4M7 7h10v4a5 5 0 0 1-10 0zM12 16v5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
    "google": '<path d="M20 12.2c0-.6 0-1.1-.1-1.7H12v3.3h4.5a3.9 3.9 0 0 1-1.7 2.5v2h2.7c1.6-1.5 2.5-3.6 2.5-6.1z"/><path d="M12 20.5c2.3 0 4.2-.8 5.5-2.1l-2.7-2.1c-.8.5-1.7.8-2.8.8a4.9 4.9 0 0 1-4.6-3.4H4.6v2.1A8.5 8.5 0 0 0 12 20.5z"/><path d="M7.4 13.7a5 5 0 0 1 0-3.4V8.2H4.6a8.5 8.5 0 0 0 0 7.6z"/><path d="M12 6.9c1.3 0 2.4.4 3.3 1.3l2.4-2.4A8.5 8.5 0 0 0 4.6 8.2l2.8 2.1A4.9 4.9 0 0 1 12 6.9z"/>',
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
}
HL_ICONS = ["motherboard", "diagnosis", "refurb", "clock"]


def icon(name):
    return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">{ICON_PATHS[name]}</svg>'


# ---------- Illustrations ----------
TRACES = ["M106 100H180L200 120H245", "M106 170H245", "M106 240H180L205 195H245",
          "M454 110H385L360 145H315", "M454 170H315", "M454 232H385L360 195H315",
          "M260 56V135", "M300 56V135", "M260 284V205", "M300 284V205"]


def hero_art():
    static = "".join(f'<path d="{d}"/>' for d in TRACES)
    live = "".join(f'<path class="trace{" slow" if i % 2 else ""}" d="{d}"/>' for i, d in enumerate(TRACES))
    pins = "".join(f'<path d="M{x} 128v7M{x} 205v7"/>' for x in range(255, 310, 10)) + \
        "".join(f'<path d="M238 {y}h7M315 {y}h7"/>' for y in range(145, 200, 10))
    parts = ('<rect x="140" y="72" width="14" height="6" rx="1"/><rect x="190" y="252" width="14" height="6" rx="1"/>'
             '<rect x="400" y="74" width="16" height="6" rx="1"/><rect x="392" y="256" width="6" height="14" rx="1"/>'
             '<rect x="128" y="200" width="6" height="14" rx="1"/><rect x="415" y="196" width="14" height="6" rx="1"/>')
    caps = ('<circle cx="150" cy="140" r="7"/><circle cx="420" cy="140" r="7"/><circle cx="160" cy="268" r="6"/>'
            '<circle cx="345" cy="262" r="6"/><circle cx="215" cy="80" r="6"/>')
    return f"""<svg viewBox="0 0 560 470" aria-hidden="true">
<defs>
<linearGradient id="hl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2a57"/><stop offset="1" stop-color="#0a1330"/></linearGradient>
<linearGradient id="hs" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#071230"/><stop offset="1" stop-color="#0b1d4a"/></linearGradient>
<linearGradient id="hb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26366a"/><stop offset="1" stop-color="#0c1532"/></linearGradient>
<linearGradient id="hc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2563eb"/><stop offset="1" stop-color="#06b6d4"/></linearGradient>
<linearGradient id="hscan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity="0"/><stop offset=".5" stop-color="#22d3ee" stop-opacity=".35"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient>
<radialGradient id="hg"><stop offset="0" stop-color="#22d3ee" stop-opacity=".7"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
<radialGradient id="hfloor"><stop offset="0" stop-color="#3b82f6" stop-opacity=".55"/><stop offset="1" stop-color="#3b82f6" stop-opacity="0"/></radialGradient>
<clipPath id="hclip"><rect x="106" y="56" width="348" height="228" rx="8"/></clipPath>
</defs>
<ellipse cx="280" cy="350" rx="270" ry="46" fill="url(#hfloor)"/>
<rect x="90" y="40" width="380" height="260" rx="18" fill="url(#hl)" stroke="rgba(255,255,255,.14)"/>
<rect x="106" y="56" width="348" height="228" rx="8" fill="url(#hs)"/>
<g clip-path="url(#hclip)">
<g fill="none" stroke="#1e3a8a" stroke-width="2" stroke-linecap="round">{static}</g>
<g fill="none" stroke="#22d3ee" stroke-width="2.4" stroke-linecap="round" opacity=".95">{live}</g>
<g fill="#1e40af">{parts}</g>
<g fill="none" stroke="#3b82f6" stroke-width="2">{caps}</g>
<circle class="pulse" cx="280" cy="170" r="80" fill="url(#hg)"/>
<g stroke="#93c5fd" stroke-width="2.5">{pins}</g>
<rect x="245" y="135" width="70" height="70" rx="9" fill="url(#hc)"/>
<rect x="257" y="147" width="46" height="46" rx="5" fill="#0a1330" opacity=".55"/>
<text x="280" y="176" text-anchor="middle" font-family="Sora,sans-serif" font-weight="800" font-size="14" fill="#fff">PLC</text>
<rect class="scan" x="106" y="40" width="348" height="40" fill="url(#hscan)"/>
</g>
<path d="M70 300H490L534 338Q538 346 528 346H32Q22 346 26 338Z" fill="url(#hb)" stroke="rgba(255,255,255,.12)"/>
<rect x="236" y="303" width="88" height="6" rx="3" fill="#33467f"/>
<path d="M104 44H456" stroke="rgba(255,255,255,.25)" stroke-width="1.5" stroke-linecap="round"/>
</svg>"""


BOARD_ART = """<svg viewBox="0 0 480 320" aria-hidden="true">
<rect x="10" y="10" width="460" height="300" rx="20" fill="#0b2a66" stroke="#1e40af" stroke-width="2"/>
<g fill="none" stroke="#1e4fb8" stroke-width="2" stroke-linecap="round">
<path d="M30 70H140L160 90H230"/><path d="M30 150H120"/><path d="M30 250H150L175 225H300"/><path d="M450 60H360L340 80H300"/>
<path d="M450 150H400"/><path d="M450 270H390L370 250H330"/><path d="M230 30V60"/><path d="M380 290V250"/>
</g>
<g fill="#1e3a8a" stroke="#3b6fe0" stroke-width="1.5">
<rect x="60" y="100" width="70" height="70" rx="8"/><rect x="170" y="60" width="90" height="60" rx="8"/>
<rect x="160" y="140" width="56" height="56" rx="6"/><rect x="390" y="100" width="50" height="80" rx="6"/>
<rect x="60" y="200" width="44" height="34" rx="5"/><rect x="230" y="250" width="70" height="30" rx="5"/>
</g>
<g fill="none" stroke="#3b82f6" stroke-width="2"><circle cx="140" cy="250" r="9"/><circle cx="330" cy="70" r="9"/><circle cx="420" cy="225" r="9"/></g>
<rect class="faultchip" x="300" y="170" width="60" height="44" rx="6"/>
<g stroke="#93c5fd" stroke-width="2"><path d="M310 163v7M320 163v7M330 163v7M340 163v7M350 163v7M310 214v7M320 214v7M330 214v7M340 214v7M350 214v7"/></g>
<g class="ring"><circle cx="330" cy="192" r="46" fill="rgba(34,211,238,.08)" stroke="#22d3ee" stroke-width="4"/><path d="M363 225l38 38" stroke="#22d3ee" stroke-width="9" stroke-linecap="round"/></g>
</svg>"""

BIG_TILE_ART = """<svg class="art" viewBox="0 0 300 260" aria-hidden="true">
<defs><radialGradient id="bt"><stop offset="0" stop-color="#22d3ee" stop-opacity=".45"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
<linearGradient id="bc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2563eb"/><stop offset="1" stop-color="#06b6d4"/></linearGradient></defs>
<circle cx="170" cy="120" r="120" fill="url(#bt)"/>
<g fill="none" stroke="#1e3a8a" stroke-width="2"><path d="M20 80H90L110 100H135M20 170H135M300 90H240L215 110H205M300 160H205M150 0V75M190 0V75M150 240V165M190 240V165"/></g>
<g fill="none" stroke="#22d3ee" stroke-width="2.4"><path class="trace" d="M20 80H90L110 100H135"/><path class="trace slow" d="M300 160H205"/><path class="trace" d="M190 0V75"/><path class="trace slow" d="M150 240V165"/></g>
<rect x="135" y="75" width="70" height="90" rx="10" fill="url(#bc)"/><rect x="148" y="90" width="44" height="60" rx="6" fill="#050a1a" opacity=".5"/>
</svg>"""

SHIELD_ART = """<svg class="shield" viewBox="0 0 200 230" aria-hidden="true">
<defs><linearGradient id="sh" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#cffafe"/></linearGradient></defs>
<path d="M100 8l82 30v62c0 56-35 101-82 122C53 201 18 156 18 100V38z" fill="url(#sh)"/>
<path d="M100 30l62 23v48c0 44-27 80-62 97-35-17-62-53-62-97V53z" fill="#1d4ed8"/>
<rect x="58" y="78" width="84" height="54" rx="6" fill="#bfdbfe"/><rect x="64" y="84" width="72" height="42" rx="3" fill="#0b1d4a"/>
<path d="M48 140H152L160 150H40Z" fill="#bfdbfe"/>
<path d="M84 105l12 12 22-24" fill="none" stroke="#22d3ee" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""


# ---------- Helpers ----------
def href(frm, to, page, anchor=""):
    """Relative link from a page in language `frm` to `page` in language `to`."""
    base = "" if frm == "en" else "../"
    d = "" if to == "en" else f"{to}/"
    return ((base + d + PAGES[page]) or "./") + anchor


def absolute(lang, page):
    site = B["site_url"].rstrip("/")
    d = "" if lang == "en" else f"{lang}/"
    return f"{site}/{d}{PAGES[page]}"


def wa_link(text):
    return f"https://wa.me/{B['whatsapp']}?text={urllib.parse.quote(text)}"


def tel():
    return f"tel:{B['phone']}"


def reviews_url():
    """All Google reviews. Uses the Place ID when set, otherwise the profile link."""
    pid = B.get("google_place_id")
    return f"https://search.google.com/local/reviews?placeid={urllib.parse.quote(pid)}" if pid else B["google_profile"]


def write_review_url():
    pid = B.get("google_place_id")
    return f"https://search.google.com/local/writereview?placeid={urllib.parse.quote(pid)}" if pid else B["google_profile"]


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
        if LOGO:
            data["image"] = B["site_url"].rstrip("/") + "/assets/" + LOGO.name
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
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#050a1a">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:locale" content="{t['locale']}">
{seo}{icons(asset)}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{FONTS[lang]}&display=swap">
<link rel="stylesheet" href="{asset}assets/style.css">
<script>{HEAD_JS}</script>
{ld}</head>
<body>
"""


HEAD_JS = ("(function(){var d=document.documentElement;d.classList.add('js');"
           "if(!('onpagereveal' in window))d.classList.add('no-vt','intro');"
           "addEventListener('pagereveal',function(e){if(!e.viewTransition){d.classList.add('intro');return}var t='push';"
           "try{var a=navigation.activation,s=sessionStorage.getItem('plc-vt');"
           "if(a&&a.navigationType==='traverse'&&a.from&&a.entry&&a.entry.index<a.from.index)t='back';"
           "else if(s&&!(a&&a.navigationType==='traverse'))t=s;sessionStorage.removeItem('plc-vt')}catch(x){}"
           "d.classList.add('vt-'+t);e.viewTransition.finished.finally(function(){d.classList.remove('vt-'+t)})})})();")

CUR = ' aria-current="true"'


def brand(lang, page):
    back = ' data-vt="back"' if page != "home" else ""
    if LOGO:
        asset = "" if lang == "en" else "../"
        inner = (f'<img class="logo-img" src="{asset}assets/{LOGO.name}" alt="" width="44" height="44">'
                 f'<span>Plug In <em>Laptop Care</em></span>')
    else:
        inner = f'<span class="logo">{icon("plug")}</span><span>Plug In <em>Laptop Care</em></span>'
    return f'<a class="brand" href="{href(lang, lang, "home")}" data-pf{back}>{inner}</a>'


def header(lang, page):
    t = T[lang]
    n = t["nav2"]
    home_a = "" if page == "home" else href(lang, lang, "home")
    langs = "".join(
        f'<a href="{href(lang, l, page)}" lang="{l}" hreflang="{l}" data-pf data-vt="fade" title="{e(T[l]["lang_name"])}"'
        f'{CUR if l == lang else ""}>{LANG_SHORT[l]}</a>' for l in LANGS)
    svc_cur = ' aria-current="page"' if page == "services" else ""
    back = ' data-pf data-vt="back"' if page != "home" else ""
    return f"""<a class="skip" href="#main">{e(t['skip'])}</a>
<header class="top"><div class="wrap bar">
{brand(lang, page)}
<nav class="menu" id="menu" aria-label="Main">
<a href="{href(lang, lang, 'services')}" data-pf{svc_cur}>{e(n['services'])}</a>
{f'<a href="{e(B["catalog_url"])}" rel="noopener" target="_blank">{e(t["refurb_cat_short"])}</a>' if B.get("catalog_url") else ""}
<a href="#how">{e(n['how'])}</a>
<a href="{home_a}#reviews"{back}>{e(n['reviews'])}</a>
<a href="{home_a}#visit"{back}>{e(n['visit'])}</a>
</nav>
<nav class="langs" aria-label="Language">{langs}</nav>
<button class="mbtn" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menu"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path class="l1" d="M4 7h16"/><path class="l2" d="M4 12h16"/><path class="l3" d="M4 17h16"/></svg></button>
<a class="btn glow" href="{e(wa_link(t['wa_text']))}" rel="noopener">{icon('whatsapp')}WhatsApp</a>
</div></header>
<main id="main">
"""


def cta_buttons(t, ghost=True):
    second = "ghost" if ghost else "dark"
    return (f'<div class="btns"><a class="btn glow" href="{e(wa_link(t["wa_text"]))}" rel="noopener">{icon("whatsapp")}{e(t["whatsapp"])}</a>'
            f'<a class="btn {second}" href="{tel()}">{icon("phone")}{e(t["call"])}</a></div>')


def status_span(t):
    return (f'<span class="status" data-status data-hours="{e(json.dumps(B["hours"]))}" '
            f'data-open="{e(t["open_now"])}" data-closed="{e(t["closed_now"])}" hidden></span>')


def hours_table(t):
    rows = "".join(
        f'<tr data-days="{days}"><td>{e(d)}</td><td>{"<br>".join(e(x) for x in h.split(", "))}</td></tr>'
        for days, (d, h) in zip(HOURS_ROW_DAYS, t["hours_rows"]))
    return f'<table class="hours">{rows}</table>'


# ---------- Sections ----------
def sec_hero(lang):
    t = T[lang]
    f = t["float"]
    track = "".join(f"<span>{e(t['services'][k]['t'])}</span>" for k in MARQUEE)
    return f"""
<section class="hero"><div class="wrap hero-g">
<div>
<p class="eyebrow rv"><b>{icon('motherboard')}</b>{e(t['hero_eyebrow'])}</p>
<h1 class="rv d1"><span>{e(t['hero_h1a'])}</span><span class="grad">{e(t['hero_h1b'])}</span></h1>
<p class="lede rv d2">{e(t['hero_p'])}</p>
<div class="rv d3">{cta_buttons(t)}</div>
<div class="trust rv d3"><a href="{e(B['google_profile'])}" rel="noopener"><span class="stars" aria-hidden="true">★★★★★</span>{e(t['rating'])}</a>{status_span(t)}</div>
</div>
<div class="stage rv d2">
{hero_art()}
<div class="chipcard c1"><i>{icon('star')}</i><span><strong>4.9 ★</strong>{e(f['rating'])}</span></div>
<div class="chipcard c2"><i>{icon('antivirus')}</i><span><strong>{e(f['warranty'])}</strong>{e(f['warranty_s'])}</span></div>
<div class="chipcard c3"><i>{icon('clock')}</i><span><strong>{e(f['open'])}</strong>{e(f['open_s'])}</span></div>
</div>
</div>
<div class="marquee" aria-hidden="true"><div class="track">{track}{track}</div></div>
</section>
"""


def sec_stats(lang):
    t = T[lang]
    items = "".join(
        f'<div class="stat rv{" d" + str(min(i, 3)) if i else ""}"><span class="num" data-count="{e(n)}" data-suf="{e(s)}"'
        f'{[" data-live=\"rating\"", " data-live=\"count\"", "", ""][i] if i < 4 else ""}>{e(n)}{e(s)}</span><p>{e(l)}</p></div>'
        for i, (n, s, l) in enumerate(t["stats"]))
    return f'<section class="stats"><div class="wrap stat-g">{items}</div></section>\n'


def sec_why(lang):
    t = T[lang]
    left = "".join(f"<li>{icon('x')}<span>{e(x)}</span></li>" for x in t["why_left"])
    right = "".join(f"<li>{icon('check')}<span>{e(x)}</span></li>" for x in t["why_right"])
    return f"""
<section><div class="wrap why-g">
<div class="board rv">
<span class="tag bad">{e(t['fault'])}</span><span class="tag good">{icon('check')}{e(t['fixed'])}</span>
{BOARD_ART}
</div>
<div>
<p class="kicker rv">{e(t['why_kicker'])}</p>
<h2 class="rv d1">{e(t['why_h2'])}</h2>
<p class="lede rv d2">{e(t['why_p'])}</p>
<div class="vs rv d3">
<div class="old"><h3>{e(t['why_left_t'])}</h3><ul>{left}</ul></div>
<div class="new"><h3>{e(t['why_right_t'])}</h3><ul>{right}</ul></div>
</div>
</div>
</div></section>
"""


def tile(t, key, size):
    s = t["services"][key]
    art = BIG_TILE_ART if size == "big" else ""
    return (f'<article class="tile rv {size}">{art}<span class="ib">{icon(key)}</span>'
            f'<h3>{e(s["t"])}</h3><p>{e(s["d"])}</p></article>')


def sec_bento(lang, layout, more):
    t = T[lang]
    link = (f'<div class="more"><a class="btn line" href="{href(lang, lang, "services")}" data-pf>{e(t["all_services"])}{icon("arrow")}</a></div>'
            if more else "")
    return f"""
<section class="bento-s" id="services"><div class="wrap">
<div class="head"><div><p class="kicker rv">{e(t['bento_kicker'])}</p><h2 class="rv d1">{e(t['bento_h2'])}</h2></div><p class="lede rv d2">{e(t['bento_p'])}</p></div>
<div class="bento">{''.join(tile(t, k, s) for k, s in layout)}</div>
{link}
</div></section>
"""


def sec_picker(lang):
    t = T[lang]
    chips = "".join(f'<button type="button" aria-pressed="false" data-svc="{k}">{e(lbl)}</button>' for k, lbl in t["symptoms"])
    data = {"wa": B["whatsapp"], "msg": t["sym_msg"], "send": t["sym_send"],
            "services": {k: t["services"][k] for k, _ in t["symptoms"]}}
    data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    tpl = "".join(f'<template id="icon-{k}">{icon(k)}</template>' for k in sorted({k for k, _ in t["symptoms"]} | {"whatsapp"}))
    return f"""
<section class="sym"><div class="wrap">
<p class="kicker rv">{e(t['sym_kicker'])}</p>
<h2 class="rv d1">{e(t['sym_h2'])}</h2>
<p class="lede rv d2">{e(t['sym_p'])}</p>
<div class="sym-g">
<div class="chips rv d2" id="picker" role="group" aria-label="{e(t['sym_h2'])}">{chips}</div>
<div class="answer empty rv d3" id="answer" aria-live="polite"><p>{e(t['sym_pick'])}</p></div>
</div>
</div>
<script type="application/json" id="picker-data">{data_json}</script>{tpl}
</section>
"""


def sec_steps(lang):
    t = T[lang]
    steps = "".join(f"<li>{e(s)}</li>" for s in t["steps"])
    return f"""
<section id="how"><div class="wrap">
<p class="kicker rv">{e(t['how_kicker'])}</p>
<h2 class="rv d1">{e(t['steps_h2'])}</h2>
<ol class="steps">{steps}</ol>
</div></section>
"""


def sec_reviews(lang):
    t = T[lang]
    themes = "".join(f"<li>{icon('check')}{e(x)}</li>" for x in t["reviews_list"])
    key, pid = B.get("google_maps_api_key", ""), B.get("google_place_id", "")
    live = (f'<div class="live" id="live-reviews" data-key="{e(key)}" data-place="{e(pid)}" data-count-tpl="{e(t["rev_count"])}" hidden>'
            f'<div class="live-head"><h3>{e(t["rev_latest"])}</h3><span class="gattr">{icon("google")}{e(t["rev_from"])}</span></div>'
            f'<div class="rlist" id="rlist"></div></div>') if key and pid else ""
    return f"""
<section class="rev" id="reviews"><div class="wrap">
<div class="rev-card rv">
<div>
<p class="kicker">{e(t['rev_kicker'])}</p>
<p class="score" data-live="rating">4.9</p>
<div class="stars" aria-hidden="true">★★★★★</div>
<p class="sub" data-live="sub">{e(t['rating'])}</p>
<div class="rbtns">
<a class="btn dark" href="{e(reviews_url())}" rel="noopener">{icon('google')}{e(t['rev_all'])}</a>
<a class="btn line" href="{e(write_review_url())}" rel="noopener">{icon('star')}{e(t['rev_write'])}</a>
</div>
</div>
<div><h2>{e(t['reviews_h2'])}</h2><p class="intro">{e(t['reviews_intro'])}</p><ul class="themes">{themes}</ul></div>
</div>
{live}
</div></section>
"""


def catalog_btn(lang):
    # Shown only when the owner's refurbished-laptop catalog link is set in content/business.json
    if not B.get("catalog_url"):
        return ""
    return (f'<a class="btn" href="{e(B["catalog_url"])}" rel="noopener" target="_blank">'
            f'{icon("refurb")}{e(T[lang]["refurb_cat"])}</a>')


def sec_refurb(lang):
    t = T[lang]
    return f"""
<section class="refurb"><div class="wrap">
<div class="ref-card rv">
<div><p class="kicker">{e(t['refurb_kicker'])}</p><h2>{e(t['refurb_h2'])}</h2><p>{e(t['refurb_p'])}</p>
<div class="btns">{catalog_btn(lang)}<a class="btn{' line' if B.get('catalog_url') else ''}" href="{e(wa_link(t['refurb_wa']))}" rel="noopener">{icon('whatsapp')}{e(t['refurb_btn'])}</a></div></div>
{SHIELD_ART}
</div>
</div></section>
"""


def sec_visit(lang):
    t = T[lang]
    return f"""
<section id="visit"><div class="wrap visit-g">
<div class="vcard rv">
<p class="kicker">{e(t['visit_kicker'])}</p>
<h2>{e(t['visit_h2'])}</h2>
<div class="vrow"><span class="ib">{icon('pin')}</span><div><strong>{e(t['address_label'])}</strong><div class="v">{e(t['address'])}</div></div></div>
<div class="vrow"><span class="ib">{icon('clock')}</span><div><strong>{e(t['hours_label'])}</strong>{hours_table(t)}</div></div>
<div class="vrow"><span class="ib">{icon('phone')}</span><div><strong>{e(t['phone_label'])}</strong><a href="{tel()}">{e(B['phone_display'])}</a></div></div>
<div class="vrow"><span class="ib">{icon('whatsapp')}</span><div><strong>{e(t['whatsapp_label'])}</strong><a href="{e(wa_link(t['wa_text']))}" rel="noopener">{e(B['whatsapp_display'])}</a></div></div>
<div class="btns"><a class="btn glow" href="{e(maps_dir())}" rel="noopener">{icon('pin')}{e(t['directions'])}</a></div>
</div>
<div class="mapbox rv d1"><iframe title="{e(t['map_title'])}" src="{e(maps_embed())}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
</div></section>
"""


def sec_final(lang):
    t = T[lang]
    return f"""
<section class="final" id="contact"><div class="wrap">
<h2 class="rv"><span>{e(t['final_h2a'])}</span><span class="grad">{e(t['final_h2b'])}</span></h2>
<p class="rv d1">{e(t['cta_p'])}</p>
<div class="rv d2">{cta_buttons(t)}</div>
</div></section>
"""


def footer(lang):
    t = T[lang]
    n = t["nav2"]
    other_langs = "".join(f'<li><a href="{href(lang, l, "home")}" lang="{l}" data-vt="fade">{e(T[l]["lang_name"])}</a></li>' for l in LANGS)
    return f"""</main>
<footer class="foot"><div class="wrap">
<div class="foot-g">
<div>{brand(lang, "footer")}
<p style="margin-top:18px">{e(t['footer_note'])}</p><p>{e(t['address'])}</p></div>
<div><strong>{e(t['nav']['contact'])}</strong><ul>
<li><a href="{tel()}">{e(B['phone_display'])}</a></li>
<li><a href="{e(wa_link(t['wa_text']))}" rel="noopener">WhatsApp {e(B['whatsapp_display'])}</a></li>
<li><a href="{e(maps_dir())}" rel="noopener">{e(t['directions'])}</a></li>
</ul></div>
<div><strong>{e(n['services'])}</strong><ul>
<li><a href="{href(lang, lang, 'home')}">{e(t['nav']['home'])}</a></li>
<li><a href="{href(lang, lang, 'services')}">{e(t['all_services'])}</a></li>
{f'<li><a href="{e(B["catalog_url"])}" rel="noopener" target="_blank">{e(t["refurb_cat_short"])}</a></li>' if B.get("catalog_url") else ""}
{other_langs}
</ul></div>
<div><strong>{e(n['reviews'])}</strong><ul>
<li><a href="{e(reviews_url())}" rel="noopener">{e(t['rev_all'])}</a></li>
<li><a href="{e(write_review_url())}" rel="noopener">{e(t['rev_write'])}</a></li>
<li><a href="{e(B['google_profile'])}" rel="noopener">{e(t['google'])}</a></li>
<li><a href="{e(B['instagram'])}" rel="noopener">Instagram @plc_vadodara</a></li>
</ul></div>
</div>
<div class="wordmark" aria-hidden="true">Plug In Laptop Care</div>
<div class="copy"><span>© {date.today().year} {e(B['name'])}</span><span>{e(B['city'])}, {e(B['region'])}</span></div>
</div></footer>
<div class="mbar"><a class="btn dark" href="{tel()}" style="background:#1b2a57">{icon('phone')}{e(t['phone_label'])}</a><a class="btn wa" href="{e(wa_link(t['wa_text']))}" rel="noopener">{icon('whatsapp')}WhatsApp</a></div>
<script src="{'' if lang == 'en' else '../'}assets/site.js" defer></script>
</body>
</html>
"""


def home(lang):
    return (head(lang, "home") + header(lang, "home") + sec_hero(lang) + sec_stats(lang) + sec_why(lang)
            + sec_bento(lang, HOME_BENTO, True) + sec_picker(lang) + sec_steps(lang) + sec_reviews(lang)
            + sec_refurb(lang) + sec_visit(lang) + sec_final(lang) + footer(lang))


def services(lang):
    t = T[lang]
    hero = f"""
<section class="phero"><div class="wrap">
<p class="kicker rv">{e(t['hero_eyebrow'])}</p>
<h1 class="rv d1">{e(t['svc_h1'])}</h1>
<p class="lede rv d2">{e(t['svc_intro'])}</p>
<div class="rv d3">{cta_buttons(t)}</div>
</div></section>
"""
    return (head(lang, "services") + header(lang, "services") + hero + sec_bento(lang, ALL_BENTO, False)
            + sec_picker(lang) + sec_why(lang) + sec_steps(lang) + sec_refurb(lang) + sec_final(lang) + footer(lang))


def icons(asset):
    if (ROOT / "src" / "favicon.png").exists():
        return (f'<link rel="icon" href="{asset}assets/favicon.png" type="image/png">\n'
                f'<link rel="apple-touch-icon" href="{asset}assets/apple-touch-icon.png">')
    return f'<link rel="icon" href="{asset}assets/favicon.svg" type="image/svg+xml">'


def favicon():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#2563eb"/><stop offset="1" stop-color="#06b6d4"/></linearGradient></defs>'
            '<rect width="24" height="24" rx="6" fill="url(#g)"/>'
            '<g fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" transform="translate(2.4 2.4) scale(.8)">'
            f'{ICON_PATHS["plug"]}</g></svg>\n')


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    shutil.copy(ROOT / "src" / "style.css", OUT / "assets" / "style.css")
    shutil.copy(ROOT / "src" / "site.js", OUT / "assets" / "site.js")
    if LOGO:
        shutil.copy(LOGO, OUT / "assets" / LOGO.name)
    for extra in ("favicon.png", "apple-touch-icon.png"):
        if (ROOT / "src" / extra).exists():
            shutil.copy(ROOT / "src" / extra, OUT / "assets" / extra)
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
        # GitHub Pages reads the custom domain from this file
        host = urllib.parse.urlparse(B["site_url"]).hostname
        if host and not host.endswith("github.io"):
            (OUT / "CNAME").write_text(host + "\n", "utf-8")
    (OUT / "robots.txt").write_text(robots, "utf-8")
    print(f"Built {len(LANGS) * len(PAGES)} pages into {OUT}")


if __name__ == "__main__":
    main()
