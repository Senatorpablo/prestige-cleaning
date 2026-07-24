# Pristine Cleaning Crew — Website

Static one-page site. Hosted free on GitHub Pages.

## Files

- `index.html` — the entire site (single page, smooth scroll)
- `style.css` — full stylesheet (navy / mint / gold palette from brand kit)
- `favicon.ico.placeholder` — replace with a real favicon

## Sections

1. **Hero** — headline + trust signals + before/after visual
2. **Services** — 6 service cards (regular, end of tenancy, deep, office, builders, emergency)
3. **Why us** — 6 differentiators (eco, same faces, insured, fair pricing, on time, guarantee)
4. **Areas** — 20+ Croydon / South London postcodes
5. **Testimonials** — 3 reviews (replace with real ones when they come in)
6. **Contact** — quote form (currently opens email client, wire to Formspree or your own endpoint later)
7. **Footer** — links, contact, service area summary

## Local preview

```bash
cd website/
python3 -m http.server 8000
# Open http://localhost:8000
```

## Deploy to GitHub Pages

The site is already on the `main` branch. To enable Pages:

1. Go to https://github.com/Senatorpablo/prestige-cleaning/settings/pages
2. Source: **Deploy from a branch**
3. Branch: `main` · Folder: `/website` (or `/` if you move the files)
4. Save — site goes live at https://senatorpablo.github.io/prestige-cleaning/ in ~1 minute

For a custom domain (`pristinecleaningcrew.co.uk`):
1. Register the domain (Namecheap, Cloudflare ~£8-10/yr)
2. In GitHub Pages settings, set Custom domain to `pristinecleaningcrew.co.uk`
3. In your domain registrar, set CNAME to `senatorpablo.github.io`
4. Enable "Enforce HTTPS" in GitHub Pages settings

## Editing the site

- **Add a new service:** copy a `.service-card` block in `index.html` and edit
- **Change colours:** edit `:root` CSS variables in `style.css`
- **Add a testimonial:** copy a `.testimonial` block and edit
- **Wire the form:** replace the `handleSubmit()` JS function to POST to your booking endpoint (Formspree, Airtable, your own API)
