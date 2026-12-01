# Pristine Cleaning Crew — Website

Static one-page site for Pristine Cleaning Crew (Croydon). Plain HTML/CSS/JS, no build step. Hosted free on GitHub Pages.

## Quick start

```bash
git clone https://github.com/Senatorpablo/prestige-cleaning.git
cd prestige-cleaning
python3 -m http.server 8000
# Open http://localhost:8000
```

## Files

- `index.html` — the entire site (single page, smooth scroll)
- `style.css` — full stylesheet (navy / mint / gold palette from `brand/BRAND_KIT.md`)
- `favicon.ico` — multi-size favicon (16/32/48 px) matching the brand mark
- `favicon.svg` — crisp SVG favicon used by modern browsers
- `logo.svg` — wordmark used in the header/footer

## Quote form — OWNER ACTION NEEDED

The quote form no longer silently opens the visitor's email client. It now:

1. If `FORMSPREE_ENDPOINT` (top of the `<script>` block in `index.html`) is configured, POSTs the submission to [Formspree](https://formspree.io) via `fetch` and shows a success/failure message.
2. If not configured, it shows a clear notice telling visitors to email/phone instead — nothing is sent and nothing is quietly lost.

**To activate it:**

1. Create an account at https://formspree.io, create a form, and copy the endpoint URL (looks like `https://formspree.io/f/abcdwxyz`).
2. In `index.html`, replace `TODO_YOUR_FORM_ID` in `FORMSPREE_ENDPOINT` with your real form ID and deploy.

That's the only change required. (Netlify users can instead drop the form onto a Netlify-hosted page and use Netlify Forms — the HTML works either way since it's a normal `form`.)

## Testimonials — placeholders, deliberately

The three cards in the "What Croydon says" section are **clearly marked neutral placeholders**. No customer reviews are invented here. Replace each with a real, verifiable quote (with the customer's permission) as reviews come in — see `customers/TESTIMONIAL_CAPTURE.md` for the collection workflow.

## Sections

1. **Hero** — headline + trust signals
2. **Services** — 6 service cards (regular, end of tenancy, deep, office, builders, emergency)
3. **Why us** — 6 differentiators
4. **Areas** — 20+ Croydon / South London postcodes
5. **Testimonials** — 3 marked placeholder cards (replace with real reviews)
6. **Contact** — quote form (Formspree-ready, fail-safe until configured)
7. **Footer** — links, contact details, service area summary

## Deploy to GitHub Pages

1. Go to https://github.com/Senatorpablo/prestige-cleaning/settings/pages
2. Source: **Deploy from a branch** → Branch: `main` · Folder: `/ (root)`
3. Save — the site goes live at https://senatorpablo.github.io/prestige-cleaning/ in ~1 minute

Custom domain (`pristinecleaningcrew.co.uk`):

1. Register the domain (Namecheap / Cloudflare, ~£8–10/yr)
2. GitHub Pages settings → Custom domain: `pristinecleaningcrew.co.uk`
3. At your registrar, point a CNAME record to `senatorpablo.github.io`
4. Enable **Enforce HTTPS** in Pages settings

## Editing the site

- **Add a service:** copy a `.service-card` block in `index.html`
- **Change colours:** edit the `:root` CSS variables in `style.css`
- **Add a testimonial:** copy one of the placeholder `.testimonial` blocks and substitute a real quote
- **Wire the form:** set `FORMSPREE_ENDPOINT` at the top of the script block (see above)
