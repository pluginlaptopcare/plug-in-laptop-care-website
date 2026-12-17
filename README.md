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

## Publishing (GitHub Pages, free)

Nothing is published yet. When the owner approves:

1. On GitHub, go to **Settings → Pages**. Choose **Deploy from a branch**, then branch `main` and folder `/docs`, and save.
2. The site appears at `https://<github-user>.github.io/plug-in-laptop-care-website/` after a minute or two.
3. **Own domain (later):** buy the domain, then add it in **Settings → Pages → Custom domain** and set the DNS records GitHub shows. Put the final address in `site_url` in `content/business.json` and rebuild. That adds the canonical links, language links and `sitemap.xml` for Google.
4. Add the website address to the Google Business Profile.

## Before going live: checklist

- [ ] Owner reviews the Gujarati and Hindi wording.
- [ ] Check the map pin points at the shop.
- [ ] Replace the drawn hero picture and icons with real photos when they're ready, and add the real logo.
- [ ] Choose the domain and set `site_url`.
- [ ] Update the "4.9★ · 130+ reviews" line if the rating changes.

See `BUSINESS_BRIEF.md` for verified business details and `AGENTS.md` for project rules.
