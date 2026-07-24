# Testimonial Capture — Pristine Cleaning Crew Croydon

The full system for turning happy customers into named, photo-attributed quotes we can use on the website, Google Business Profile, Instagram, and printed leaflets.

---

## The principle

A testimonial asked too early feels like begging. Asked too late, the moment has gone. **The sweet spot is 1–3 hours after the clean finishes, when the house still smells clean and the customer is still standing in the kitchen thinking "this is lovely".**

> We split this into **two captures** that run in sequence:
> 1. **First clean** → in-person ask, same day, while the wow is fresh
> 2. **Every clean after** → 24h-later WhatsApp ask, lazy one-tap reply
>
> This gets us long-form quotes from the first visit (rare, high value) and a steady drip of short ones for social.

---

## Capture #1 — In-person, after the first clean (HIGHEST VALUE)

### When
**Within 30 minutes of finishing the clean.** Before you put the vacuum back in the car, before you take your gloves off in the hall. While the customer is still walking around the rooms going "oh this is nice".

### Who asks
Whoever the customer bonded with on the visit. If it was a two-person team, the lead asks. **Never the silent cleaner in the background** — that feels transactional.

### The script (memorise this, don't read it)

> "Quick thing before I head out — I'm going to send you a one-question
> text in about an hour. It's just 'on a scale of 1–10, how do you
> feel about the clean, and would you be happy for us to use what
> you say on our website?' You can ignore it if life's too busy.
> But if you're happy — even just one sentence is gold for a small
> Croydon business."

That opening line does **four** jobs:
1. Sets the expectation that something's coming (so they're not surprised)
2. Pre-frames the question as a 1–10 (research by Reichheld — the
   promoter question — gets usable answers; "any feedback?" gets nothing)
3. Asks **for permission in advance** (we still need to ask formally
   before publishing — UK GDPR + copyright)
4. Gives them a graceful out (no hard sell)

### The actual ask, 60–90 min later (WhatsApp)

Send via WhatsApp Business "quick reply" — saved as `testimonial_first`:

```
Hi {firstName} 👋

All wrapped up at {addressShort} — hope you're enjoying the result!

Quick one — would you mind giving us a sentence or two we could
use on our website? Totally optional, no pressure.

Either reply here or tap the link — takes 30 seconds:
{testimonialFormLink}

Thanks so much 🙏
{ownerName}
```

### The form (Google Form, takes 30 seconds to fill)

Form title: `Share your Pristine Cleaning Crew experience`

| # | Question | Type | Required |
|---|---|---|---|
| 1 | Your first name (or initials — totally your call) | Short answer | ✅ |
| 2 | Your Croydon neighbourhood (e.g. "South Croydon", "Shirley") — only used to make the quote feel local | Short answer | ❌ |
| 3 | On a scale of 1–10, how happy are you with the clean? | Linear scale 1–10 | ✅ |
| 4 | In your own words, what stood out? (1–3 sentences — anything from a single line to a paragraph) | Paragraph | ✅ |
| 5 | May we use this on our website, Google profile, and social media? | Multiple choice | ✅ |
|   | Options: `Yes — name and neighbourhood`, `Yes — but initials only`, `Yes — but please keep it anonymous`, `No, just for internal use` | | |
| 6 | Would you be open to a quick before/after photo of the property for our portfolio? | Multiple choice | ❌ |
|   | Options: `Yes, I'd like to discuss`, `No thanks`, `Maybe later` | | |
| 7 | Anything we could have done better? (totally optional — honest answers only) | Paragraph | ❌ |

Form responses sheet tab: `Testimonials` with columns: `date, name, neighbourhood, score, quote, permission, photoInterest, improvements, usedOnSite, usedOnSocial, archived`.

**Why the 1–10 question?** It's the NPS mechanic. Anyone scoring **9 or 10** is a "promoter" — usable quote. **7 or 8** is a "passive" — quietly fix what they mentioned and don't ask again for 6 months. **6 or below** is a detractor — refund/redo, never publish, escalate.

### Use gates

| Score | Action |
|---|---|
| 9–10 + permission ≥ "initials only" | ✅ Add to testimonial pool, eligible for site/social |
| 9–10 + "anonymous" | ✅ Use, but with "[Customer in Addiscombe]" or similar |
| 9–10 + "No" | ❌ Internal use only — log in `Testimonials` sheet, never publish |
| 7–8 | Reply thanking them, fix the issue, **do not ask for testimonial** for 6 months |
| ≤6 | Same-day reply with apology + free redo of missed area, escalate to owner |

### Photo permission (before/after portfolio)

**Do not** take a before/after photo on the day. Ask the form, then follow up separately with a written permission + release. Use this form for the release (Google Form Q6 is the ask; the release is below).

**Standard photo release wording (email template `photo_release`):**

```
Hi {firstName},

Thanks for saying yes to a before/after photo. Could you reply to
this email with one line:

  "I give Pristine Cleaning Crew permission to use photos of {addressShort}
  taken on {date} on their website and social media, and confirm I
  own/have authority over the property."

I'll then book a 15-min slot with you for the after photo (or you
can send one in yourself — kitchen worktop, bathroom, whatever
you're proudest of).

Thanks!
{ownerName}
```

Only publish the photo when the email reply (or signed form) is in the
`Testimonials` sheet `photoReleaseReceived` column = TRUE.

---

## Capture #2 — Every clean after the first (low-friction drip)

The first visit is the one customers remember most, so we over-invest there. From clean #2 onwards, switch to a 24h-later WhatsApp nudge.

### Trigger
Apps Script runs daily at 18:00. For each `BOOKED` job whose end-time was 24h ago and whose `lastTestimonialAsk` column is empty or > 90 days old, send the WhatsApp.

### Message (WhatsApp Business quick reply `testimonial_recurring`)

```
Hi {firstName} — hope yesterday's clean is still looking good! 

If you've got 10 seconds, a 1-tap "yes" or "no" really helps:
{testimonialFormLink}

🙏
{ownerName}
```

Cap to **once per customer per 90 days** — pestering kills goodwill faster than silence.

---

## Multi-channel capture (when in-person + WhatsApp both fail)

| Channel | When | How |
|---|---|---|
| **Email signature** | Every email, every customer | Signature line: `Loved the clean? Leave a 30-sec review → {reviewLink}` |
| **End-of-job report** | Every clean | Last line: `Reply with one sentence about today and we'll feature you on our site (with your permission).` |
| **Leaflet / business card** | On request | Tear-off card: `Your review in 30 seconds → prestigecleaning.example/review` (QR code) |
| **Nextdoor / Facebook post** | Monthly | Quote a customer (with their explicit written permission, redacted if they asked), tag the neighbourhood, ask the community who else wants a clean |

> The Google review ask is a separate flow covered in
> `REVIEW_REQUEST_AUTOMATION.md` — testimonials ≠ reviews. Don't merge
> them. Reviews are stars on Google; testimonials are quotes on your
> site. Different asks, different cadence.

---

## Where testimonials live (publishing workflow)

`Testimonials` sheet → manual review by owner (5 min on a Sunday) →
copy quote into `Site Testimonials` sheet with `live=true` →
website (built on a static site, e.g. Astro or Next.js) reads from a
JSON file you export from that sheet.

Status fields to track on the website:

| Status | Meaning | Where it appears |
|---|---|---|
| `live` | Approved + in use | Website testimonials carousel, Instagram, leaflet |
| `archive` | Approved but rotated out | Internal only — bring back if `live` runs thin |
| `rejected` | Permission = no, or score ≤ 6 | Never publish |

Always store the **original permission choice** so you can prove
consent if challenged.

---

## Incentive — what we offer, what we don't

| Allowed | Not allowed |
|---|---|
| £5 off next clean for the testimonial (after we've used it) | Cold cash for the quote |
| Free add-on (e.g. "next clean, oven interior included free") | Discount on the clean they just had (extortion-y) |
| Public credit ("Sarah in Shirley") — most customers prefer this | Gift cards with cash value (UK ASA / CMA rule) |
| Name in the running for "Customer of the Month" on Instagram story (if you've asked, and they said yes) | Pre-approval to use before the form is signed |

**Always disclose the £5 incentive *after* the testimonial is written**, not before. Pre-incentive quotes read as paid and worthless.

---

## KPIs to track (in the `Testimonials` sheet pivot table)

- Testimonials captured per week
- % of completed jobs that produce a testimonial
- Average score (1–10) — should be ≥ 9.0
- % testimonials with `permission = "Yes — name and neighbourhood"` — should be ≥ 60% (this is the social-proof gold)
- Testimonial → referral conversion (10–15% is good)

---

## Acceptance checklist

- [ ] Testimonial Google Form built + linked in WhatsApp quick replies
- [ ] `Testimonials` sheet created with all status columns
- [ ] NPS gate (9–10 only for publishing) understood by the team
- [ ] Photo release wording saved as `photo_release` email template
- [ ] In-person script memorised and rehearsed once
- [ ] Recurring WhatsApp trigger installed and capped at 90 days
- [ ] First 5 testimonials published on the website
