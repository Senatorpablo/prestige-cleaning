# Onboarding Email Sequence — Pristine Cleaning Crew Croydon

Sent automatically via Apps Script after the booking confirmation (see `BOOKING_SYSTEM.md`). Five emails, fired by trigger — Day 0, Day −1 (pre-visit), Day 0 (post-walkthrough), Day 1 (post-clean), Day 30 (review pulse).

All copy lives in this file. The Apps Script reads the template body from a `Templates` sheet (column-keyed) so we can tweak wording without touching code.

---

## Trigger map

| # | When | Trigger | Channel | Purpose |
|---|---|---|---|---|
| 1 | +5 min after booking | `autoBook` script | Email | Welcome + what to expect |
| 2 | 24h before clean | `sendReminders` script | WhatsApp | Day-before prep nudge |
| 3 | 30 min after walkthrough | Manual "send" button on sheet | Email | After-visit recap |
| 4 | 24h after clean | `autoReviewRequest` script | Email + WhatsApp | Feedback ask + review request (see REVIEW_REQUEST_AUTOMATION.md) |
| 5 | 30 days after first clean | Apps Script time trigger | Email | Relationship pulse + referral ask (see REFERRAL_PROGRAM.md) |

> Trigger #1 fires inside the same `autoBook` Apps Script from BOOKING_SYSTEM.md — just chain the `sendWelcome()` call after the `MailApp.sendEmail` confirmation block.

---

## Email 1 — Welcome (sent +5 min after booking)

**Subject:** `Welcome to Pristine Cleaning Crew — here's how the first visit works`

**Preheader (inbox preview):** Quick guide to your first clean, what to expect, and how to prep.

```html
<!doctype html>
<html><body style="font-family:-apple-system,Helvetica,Arial,sans-serif;color:#222;max-width:600px;margin:0 auto;padding:24px;">

<p>Hi {firstName},</p>

<p>Thanks for booking <strong>Pristine Cleaning Crew</strong> for
  <strong>{cleanType}</strong> on <strong>{day} {date}</strong>. This
  email is the cheat-sheet for your first visit — feel free to skim
  now and refer back to it later.</p>

<h3 style="margin-top:28px;">🗓  Your booking</h3>
<table style="border-collapse:collapse;">
  <tr><td style="padding:4px 12px 4px 0;color:#666;">Service</td>
      <td>{cleanType}</td></tr>
  <tr><td style="padding:4px 12px 4px 0;color:#666;">Date & time</td>
      <td>{day} {date}, arriving between {arrivalWindow}</td></tr>
  <tr><td style="padding:4px 12px 4px 0;color:#666;">Property</td>
      <td>{bedrooms} bed · {bathrooms} bath · {propType}</td></tr>
  <tr><td style="padding:4px 12px 4px 0;color:#666;">Address</td>
      <td>{address}</td></tr>
  <tr><td style="padding:4px 12px 4px 0;color:#666;">Quote</td>
      <td><strong>{price}</strong> (VAT included)</td></tr>
</table>

<h3 style="margin-top:28px;">🚪  How we get in</h3>
<p>{accessRecap}</p>
<p>If anything's changed (new key safe code, different neighbour, alarm
  code), just hit reply or WhatsApp us — we'll update the job card.</p>

<h3 style="margin-top:28px;">🧹  What to expect on the first visit</h3>
<ol>
  <li><strong>10 min before</strong> the window — we arrive, knock, and
    do a quick walkthrough with you (or alone if you're at work — we'll
    call from the door).</li>
  <li><strong>Priorities chat</strong> — 2 minutes, no jargon. Any
    spots you want focused, any areas off-limits, pets to keep away
    from, anything broken we should know about.</li>
  <li><strong>The clean</strong> — we work top to bottom, kitchen and
    bathrooms last, full checklist (we'll bring everything including
    eco-friendly products and a HEPA vacuum).</li>
  <li><strong>End-of-job report</strong> — sent by email within an
    hour, with photos if you want them (just tell us on the day).</li>
</ol>

<h3 style="margin-top:28px;">🏠  Prep — what helps (and what doesn't matter)</h3>
<ul>
  <li><strong>Yes please:</strong> pick up clothes/floors, dishes off
    the sides, surface clutter on desks.</li>
  <li><strong>Don't worry about:</strong> making the bed, deep tidying,
    moving furniture. We'll work around it.</li>
  <li><strong>Pets:</strong> keep them somewhere they're comfortable —
    cupboard under stairs, a room, with a neighbour. We'll shut doors
    and be careful but they're usually happier not under our feet.</li>
  <li><strong>Parking:</strong> if you have a permit or specific bay,
    let us know — Croydon wardens don't mess about.</li>
</ul>

<h3 style="margin-top:28px;">💳  Payment terms</h3>
<ul>
  <li><strong>One-off cleans:</strong> pay on the day — card reader,
    bank transfer, or cash. Invoice emailed.</li>
  <li><strong>Regular cleans (weekly / fortnightly / monthly):</strong>
    billed the day after each clean, payment by standing order or card
    within 7 days. First clean is paid on the day as normal.</li>
  <li><strong>No deposits, no joining fees.</strong></li>
  <li>Cancel anytime with 24 hours' notice — no fees, no awkwardness.</li>
</ul>

<h3 style="margin-top:28px;">💬  Giving feedback</h3>
<p>The fastest way to make us better is a 30-second reply to this
  email, or a WhatsApp message. Tell us:</p>
<ul>
  <li>What we nailed (we'll keep doing it)</li>
  <li>What we missed (we'll redo it on the next visit, free, and
    add it to the job card)</li>
  <li>Anything you'd like us to do differently next time</li>
</ul>
<p>After your first clean you'll also get a one-tap Google review
  request — if you've got 30 seconds, it really helps a small
  Croydon business.</p>

<p style="margin-top:32px;">Looking forward to it,<br>
  <strong>{ownerName}</strong><br>
  Pristine Cleaning Crew Croydon<br>
  📞 {phone} &nbsp;·&nbsp; 💬 <a href="https://wa.me/{whatsappDigits}">WhatsApp</a></p>

</body></html>
```

---

## Email 2 — Day-before WhatsApp (sent 24h before, see BOOKING_SYSTEM.md)

Already covered in `BOOKING_SYSTEM.md §7`. Not repeated here.

---

## Email 3 — Post-walkthrough recap (sent 30 min after first clean starts)

**Triggered by:** Manual button on `Customer Pipeline` sheet — column V = "Send Recap" dropdown; the script reads V and sends.

**Subject:** `We're underway at {addressShort} — quick recap`

```
Hi {firstName},

Quick note from the door at {addressShort}:

✅  Walkthrough done. Priorities noted: {priorities}
🔑  Access: {accessRecap}
🐶  Pets: kept {petPlan} (e.g. "in the kitchen, doors shut")
⏱  Estimated finish: {finishTime}

While we're working, we don't need anything from you. We'll send a
full end-of-job report with photos (if you've said yes) within an
hour of finishing.

Anything urgent? WhatsApp {whatsapp}.

{ownerName}
```

> One-liner you can send from your phone via WhatsApp Business
> "quick replies" — keep it as a saved message for speed.

---

## Email 4 — Post-clean feedback + review (sent 24h after)

This is a 2-in-1: feedback ask + Google review ask. Covered in
detail in `REVIEW_REQUEST_AUTOMATION.md`. The subject is:

```
How did {firstName}'s first clean go? Quick reply helps us massively
```

---

## Email 5 — 30-day pulse + referral (sent 30 days after first clean)

**Trigger:** Apps Script time-driven trigger, runs daily, fires when `now - first_clean_date === 30 days` and `col AB ≠ "SENT"`.

**Subject:** `A month in — how are we doing? (and a small thank-you)`

```html
<!doctype html>
<html><body style="font-family:-apple-system,Helvetica,Arial,sans-serif;color:#222;max-width:600px;margin:0 auto;padding:24px;">

<p>Hi {firstName},</p>

<p>It's been a month since your first Prestige clean — thanks for
  trusting us in your home.</p>

<p>Three quick things:</p>

<h3>1️⃣  How's it going?</h3>
<p>Hit reply with one of:
  <br>👍  Love it, keep it the same
  <br>🤔  Mostly good, would change one thing: {free text}
  <br>👎  Not quite right, let's chat</p>

<h3>2️⃣  Refer a neighbour, get £10 off</h3>
<p>Know someone in Croydon (or your street) who'd like a clean? Pass
  on this link:</p>
<p style="background:#f4f4f4;padding:12px;border-radius:6px;
          font-family:monospace;">
  {referralLink}
</p>
<p>When they book and complete their first clean, <strong>you get
  £10 off your next visit</strong> and they get £10 off too. No
  cap, no expiry — see <a href="https://prestigecleaning.example/ref">
  full terms</a>.</p>

<h3>3️⃣  Anything we've slipped on?</h3>
<p>If a detail's fallen off (we missed a date, forgot a preference,
  didn't send a photo when you asked), tell me and I'll fix it. I'd
  rather know.</p>

<p style="margin-top:32px;">Cheers,<br>
  <strong>{ownerName}</strong><br>
  Pristine Cleaning Crew Croydon</p>

</body></html>
```

---

## Variables (placeholders Apps Script fills)

| Token | Source |
|---|---|
| `{firstName}` | Form Q1, first word |
| `{cleanType}` | Form Q9 |
| `{day} {date}` | Calendar event start, formatted `Europe/London` |
| `{arrivalWindow}` | `[start−30min, start+30min]` formatted `h:mm a` |
| `{bedrooms}` / `{bathrooms}` / `{propType}` | Form Q6, Q7, Q5 |
| `{address}` / `{addressShort}` | Form Q4 (short = first line) |
| `{price}` | From `Price List` sheet, looked up by bed/bath/cleanType |
| `{accessRecap}` | "Key safe: {code}" or "Spare key with {neighbour}" etc. |
| `{whatsapp}` / `{whatsappDigits}` | Business WhatsApp number |
| `{ownerName}` / `{phone}` | Constants in `Templates` sheet |
| `{priorities}` / `{petPlan}` / `{finishTime}` | Filled by operator on the day, column V/W/X |

---

## Where to put the templates

Add a `Templates` tab in `Customer Pipeline` with this header row and one row per template:

| A: key | B: subject | C: htmlBody |
|---|---|---|
| `welcome` | `Welcome to Pristine Cleaning Crew…` | (paste above) |
| `recap` | `We're underway at…` | (paste above) |
| `pulse30` | `A month in — how are we doing?` | (paste above) |

Apps Script reads them with:

```javascript
function template(key) {
  var sh = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Templates");
  var rows = sh.getDataRange().getValues();
  for (var i = 1; i < rows.length; i++) {
    if (rows[i][0] === key) return { subject: rows[i][1], html: rows[i][2] };
  }
}
```

That way wording edits never require code changes.

---

## Acceptance checklist

- [ ] Welcome email fires within 5 min of every booking
- [ ] No merge tokens left unsubstituted (search for `{` in sent copies)
- [ ] All 4 emails render correctly on iPhone Mail, Gmail Android, Outlook desktop
- [ ] Unsubscribe link in footer (Gmail ToS requires it for bulk — use a Google Form opt-out and link to it)
- [ ] Templates sheet populated, `template()` helper tested
- [ ] Day 30 trigger installed + tested with a fake date in the past
