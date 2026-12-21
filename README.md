# Plug In Laptop Care — website

The website for Plug In Laptop Care, a laptop and desktop repair shop on New Sama Road, Vadodara.
It's a fast static site with Home and Services pages in English, Gujarati and Hindi.

| Page | English | Gujarati | Hindi |
|---|---|---|---|
| Home | `docs/index.html` | `docs/gu/index.html` | `docs/hi/index.html` |
| Services | `docs/services.html` | `docs/gu/services.html` | `docs/hi/services.html` |

## How to change the text

1. **Phone, WhatsApp, address, hours, links:** edit `content/business.json`.
2. **Wording:** edit `content/en.json`, `content/gu.json` or `content/hi.json`.
3. **Look and colours:** edit `src/style.css`.
4. Rebuild the pages with `python3 build.py` (on Windows: `py build.py`). This needs only Python, with nothing extra installed.
5. Commit and push. Never edit the files in `docs/` by hand, because the next build overwrites them.

The opening hours appear in two places. `business.json` is used for Google's business data and the "Open now" badge. Each language file holds the hours text shown on the page. If the hours change, update both.

## Publishing (GitHub Pages, free) at www.pluginlaptopcare.in

The live site is built from branch `main`, folder `/docs`. `site_url` in `content/business.json` is
`https://www.pluginlaptopcare.in/`; the build writes `docs/CNAME`, `sitemap.xml`, canonical and language links from it.

1. GitHub → repository **Settings → Pages** → Source **Deploy from a branch** → branch `main`, folder `/docs` → **Save**.
2. In the same page, **Custom domain**: `www.pluginlaptopcare.in` → **Save** (the CNAME file already holds it).
3. GoDaddy → **My Products → pluginlaptopcare.in → DNS → DNS Records** (GitHub's official addresses):

   | Type  | Name | Value                      |
   |-------|------|----------------------------|
   | A     | @    | 185.199.108.153            |
   | A     | @    | 185.199.109.153            |
   | A     | @    | 185.199.110.153            |
   | A     | @    | 185.199.111.153            |
   | CNAME | www  | pluginlaptopcare.github.io |

   Delete GoDaddy's own `A @` record (often shown as "Parked") and any old `CNAME www` first.
   Do not touch MX/TXT records used for email.
4. When GitHub shows the DNS check as successful, tick **Enforce HTTPS** (the certificate can take up to an hour).
5. Afterwards: add the website to the Google Business Profile, add the site to Google Search Console and submit
   `https://www.pluginlaptopcare.in/sitemap.xml`, and add `https://www.pluginlaptopcare.in/*` to the Maps API key's
   website restrictions.
## Live Google reviews (automatic)

The Reviews section shows the live Google rating, review count and the latest 5 reviews (Google chooses which 5).
They load from Google each time someone opens the page, so new reviews appear by themselves.
Until the two settings below are filled in, the site shows the fixed 4.9★ summary instead.

1. **Place ID:** open https://developers.google.com/maps/documentation/places/web-service/place-id, search for
   "Plug In Laptop Care, New Sama Road" and copy the Place ID (it starts with `ChIJ`).
2. **API key** at https://console.cloud.google.com:
   - Create a project (e.g. `plc-website`) and add a billing account. Google asks for a card, and a small shop site normally stays within Google's free monthly usage.
   - Under **APIs & Services → Library**, enable **Maps JavaScript API** and **Places API (New)**.
   - Under **APIs & Services → Credentials**, click **Create credentials → API key**, then edit the key:
     - Application restrictions: **Websites**. Add `https://pluginlaptopcare.github.io/*` (and your own domain later).
     - API restrictions: **Maps JavaScript API** and **Places API (New)** only.
   - Under **Billing → Budgets & alerts**, set a small monthly budget with an email alert as a safety net.
3. Put both values in `content/business.json` (`google_maps_api_key`, `google_place_id`) and run `python3 build.py`.

The key is visible in the website's code, which is normal for Google Maps keys. The website restriction above stops anyone else from using it.

## "Write a review" QR poster

`print/review-poster.pdf` is an A5 poster for the shop counter (also prints fine on A4).
After adding the Place ID, run `pip install qrcode` and `python3 tools/make_review_poster.py`. The QR code then opens the
"write a review" box directly instead of the business profile. Print `print/review-poster.html` from a browser, or ask Claude to remake the PDF.

## Before going live: checklist

- [ ] Owner reviews the Gujarati and Hindi wording.
- [ ] Check the map pin points at the shop.
- [ ] Replace the drawn hero picture and icons with real photos when they're ready, and add the real logo.
- [x] Domain chosen: `www.pluginlaptopcare.in` (`site_url` set).
- [ ] Add the Google API key and Place ID for live reviews (see above).

See `BUSINESS_BRIEF.md` for verified business details and `AGENTS.md` for project rules.
