#!/usr/bin/env python3
"""Makes print/review-poster.html: an A5 counter poster with a QR code to the Google review page.

Needs: pip install qrcode
Run:   python3 tools/make_review_poster.py   then open the HTML file and print it (A5 or A4).
When google_place_id is set in content/business.json, the QR opens the "write a review" box directly.
"""
import base64
import html
import io
import json
import sys
from pathlib import Path

import qrcode
import qrcode.image.svg

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402  (reuses the same links and text)

B, T, e = build.B, build.T, html.escape
url = build.write_review_url()
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0, box_size=10)
qr.add_data(url)
qr.make(fit=True)
svg = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage).to_string(encoding="unicode")
logo = ROOT / "src" / "logo.png"
logo_tag = (f'<img src="data:image/png;base64,{base64.b64encode(logo.read_bytes()).decode()}" alt="">'
            if logo.exists() else "")
lines = "".join(f'<div class="l" lang="{l}"><h2>{e(T[l]["qr_h"])}</h2><p>{e(T[l]["qr_p"])}</p></div>' for l in build.LANGS)
thanks = " · ".join(e(T[l]["qr_thanks"]) for l in build.LANGS)
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Review us on Google – {e(B['name'])}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sora:wght@700;800&family=Plus+Jakarta+Sans:wght@500;700&family=Noto+Sans+Gujarati:wght@500;700&family=Noto+Sans+Devanagari:wght@500;700&display=swap">
<style>
@page{{size:A5;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:"Plus Jakarta Sans","Noto Sans Gujarati","Noto Sans Devanagari",sans-serif;color:#0b1224;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.p{{width:148mm;height:210mm;margin:0 auto;display:flex;flex-direction:column;overflow:hidden}}
.top{{background:#050a1a;color:#fff;padding:9mm 10mm 8mm;display:flex;align-items:center;gap:4mm;background-image:radial-gradient(60% 120% at 90% 0%,rgba(37,99,235,.6),transparent 70%)}}
.top img{{width:16mm;height:16mm}}
.top b{{font:800 7.2mm/1 Sora,sans-serif;letter-spacing:-.02em}}.top b em{{font-style:normal;color:#93c5fd}}
.top span{{display:block;font-size:3.4mm;color:#b9c6e4;margin-top:1.5mm}}
.mid{{flex:1;padding:7mm 10mm 0;display:flex;flex-direction:column;align-items:center;text-align:center}}
.stars{{color:#f5b301;font-size:8mm;letter-spacing:1.5mm;margin-bottom:2mm}}
.l h2{{margin:0;font:700 6mm/1.2 Sora,"Noto Sans Gujarati","Noto Sans Devanagari",sans-serif}}
.l[lang=gu] h2,.l[lang=hi] h2{{font-family:"Noto Sans Gujarati","Noto Sans Devanagari",sans-serif;font-size:5.2mm}}
.l p{{margin:1mm 0 3.2mm;font-size:3.5mm;color:#475569;line-height:1.35}}
.qr{{margin:2mm 0 3mm;padding:5mm;border-radius:6mm;border:1.2mm solid #2563eb;width:62mm;height:62mm}}
.qr svg{{width:100%;height:100%;display:block}}
.g{{display:inline-flex;align-items:center;gap:2mm;font-weight:700;font-size:4mm}}
.foot{{padding:5mm 10mm 7mm;text-align:center;font-size:3.3mm;color:#475569;border-top:.4mm solid #e3e9f6}}
.foot strong{{color:#0b1224}}
@media screen{{body{{background:#e9edf5;padding:20px}}.p{{background:#fff;box-shadow:0 10px 40px rgba(0,0,0,.15)}}}}
</style></head><body><div class="p">
<div class="top">{logo_tag}<div><b>Plug In <em>Laptop Care</em></b><span>{e(B['city'])} · {e(B['phone_display'])}</span></div></div>
<div class="mid"><div class="stars">★★★★★</div>{lines}
<div class="qr">{svg}</div><div class="g">Google · {thanks}</div></div>
<div class="foot"><strong>{e(B['name'])}</strong> · {e(T['en']['address'])}</div>
</div></body></html>"""
out = ROOT / "print" / "review-poster.html"
out.write_text(page, "utf-8")
print("QR opens:", url)
print("Wrote", out)
