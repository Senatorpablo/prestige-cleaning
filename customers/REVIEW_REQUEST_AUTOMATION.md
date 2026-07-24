# Review Request Automation — Pristine Cleaning Crew Croydon

The full automated Google review request flow. Triggers off `Customer Pipeline` sheet, fires from Apps Script, sends both email and WhatsApp so the customer only needs to tap once.

---

## The goal

Get a steady flow of **5-star Google reviews** on the Google Business Profile (GBP). Reviews drive map-pack rankings, which is the single highest-ROI channel for a Croydon cleaning company.

**Targets:**
- 1 review per completed job (or 1 per customer per 60 days — see cap below)
- 4.9★ average on GBP
- ≤ 1.5 days from clean → review

---

## Flow overview

```
Clean finishes
    │
    ▼  (manual — operator clicks "Mark Done" in sheet, column V = DONE)
    │
    ▼  24h later
    │
    ├──→ Email 1  (auto)  ──→  Customer taps  →  Google review form  →  ⭐⭐⭐⭐⭐
    │                                                                      
    │  72h after Email 1, no review detected:
    │
    ├──→ WhatsApp nudge  (auto, link-only — no message text we compose)
    │
    │  7 days after clean, still no review:
    │
    └──→ Email 2  (manual review before send — never spam)
```

> "No review detected" detection: Google doesn't expose a webhook for new
> reviews, so we can't auto-detect in real time. The pragmatic substitute
> is the **unsubscribe link click** — if the customer clicks the
> "remind me again" link, mark the row as reviewed-reminded. If they
> don't click within 7 days, send the manual Email 2.

---

## Step 1 — Get the direct review link from Google

1. Open **Google Business Profile** → `business.google.com/manage`
2. Home → **Get more reviews** → copy the short link
3. It looks like: `https://g.page/r/CfLfSomePlaceId/review`
4. **Use the short link, not the long one** — the long one has tracking junk that breaks in email.

Test it: open the link in incognito on your phone. You should land directly on the "Rate and review" box with the star picker pre-open. If it asks you to log in or search for the business, you've got the wrong link.

Store in `Customer Pipeline` sheet, `Settings` tab, cell **B2**:

```
reviewLink   |  https://g.page/r/CfLfSomePlaceId/review
```

---

## Step 2 — Mark a clean as done (operator action)

The whole pipeline depends on this single human action. In `Customer Pipeline`:

- Column **V** = `Job Status` (dropdown: `BOOKED`, `DONE`, `CANCELLED`, `RESCHEDULED`)
- Operator sets V = `DONE` when the clean is finished and the end-of-job report is sent
- Apps Script `onEdit` trigger detects V → DONE and starts the review clock

Add this trigger function in Apps Script (lives next to `autoBook`):

```javascript
function onEdit(e) {
  var sheet = e.source.getActiveSheet();
  if (sheet.getName() !== "Jobs") return;
  var row = e.range.getRow();
  if (e.range.getColumn() !== 22) return;          // column V
  if (e.value !== "DONE") return;

  var data = sheet.getRange(row, 1, 1, sheet.getLastColumn()).getValues()[0];
  sheet.getRange(row, 23).setValue(new Date());     // col W = done_at
  sheet.getRange(row, 24).setValue("PENDING");     // col X = review_state
  sheet.getRange(row, 25).setValue(0);              // col Y = review_nudges
  sheet.getRange(row, 26).setValue("");             // col Z = reviewed_at
  sheet.getRange(row, 27).setValue("");             // col AA = last_reminder_at
}
```

Install as `onEdit` trigger → **From spreadsheet → On change**.

---

## Step 3 — Email 1 (24h after done)

`autoReviewRequest` runs hourly. For each row where:
- `X = "PENDING"`
- `now - W >= 24h`
- `Y < 1` (only one automated email)

…send the email and set `Y = 1`, `X = "SENT_T1"`.

```javascript
function autoReviewRequest() {
  var sheet = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Jobs");
  var rows  = sheet.getDataRange().getValues();
  var now   = new Date();
  var settings = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Settings");
  var reviewLink = settings.getRange("B2").getValue();
  var unsubscribe = settings.getRange("B3").getValue();   // Google Form URL

  for (var i = 1; i < rows.length; i++) {
    var r = rows[i];
    if (r[23] !== "PENDING" || r[24] >= 1) continue;
    var doneAt = r[22];
    if (!(doneAt instanceof Date)) continue;
    var hrs = (now - doneAt) / 36e5;
    if (hrs < 24 || hrs > 96) continue;       // only fire in the 24-96h window

    var tpl = template("review_t1");
    var html = tpl.html
      .replace(/{firstName}/g, r[1].split(" ")[0])
      .replace(/{cleanType}/g, r[9])
      .replace(/{reviewLink}/g, reviewLink)
      .replace(/{unsubscribe}/g, unsubscribe);

    MailApp.sendEmail({
      to: r[3],
      subject: tpl.subject,
      htmlBody: html
    });

    sheet.getRange(i + 1, 25).setValue(1);                  // Y
    sheet.getRange(i + 1, 24).setValue("SENT_T1");          // X
    sheet.getRange(i + 1, 27).setValue(new Date());         // AA
  }
}
```

### Template (`review_t1` row in the `Templates` sheet)

**Subject:** `Quick favour? A 30-sec Google review for Pristine Cleaning Crew 🙏`

**HTML body:**

```html
<!doctype html>
<html><body style="font-family:-apple-system,Helvetica,Arial,sans-serif;
                  color:#222;max-width:600px;margin:0 auto;padding:24px;">

<p>Hi {firstName},</p>

<p>Hope you're still enjoying yesterday's <strong>{cleanType}</strong> at
  your place. Quick favour — if you've got 30 seconds, a Google
  review would mean a huge amount to a small Croydon business like
  ours.</p>

<p>It genuinely takes less time than making a cup of tea:</p>

<p style="text-align:center;margin:28px 0;">
  <a href="{reviewLink}"
     style="background:#0b8043;color:#fff;text-decoration:none;
            padding:14px 24px;border-radius:6px;font-weight:600;
            display:inline-block;">
    ⭐ Leave a Google review
  </a>
</p>

<p>The button takes you straight to the review box — just pick a
  star count and write a sentence. Screenshots of what to expect
  on the next page are below if it's helpful.</p>

<p>Even a line like <em>"Great job, very thorough, will use again"</em>
  makes a real difference. Thanks either way.</p>

<p style="margin-top:32px;">Cheers,<br>
  <strong>{ownerName}</strong><br>
  Pristine Cleaning Crew Croydon</p>

<p style="font-size:12px;color:#999;margin-top:32px;">
  Not the right time? <a href="{unsubscribe}">Pause review requests for 90 days</a>.
</p>

</body></html>
```

> **Why the unsubscribe link?** UK ICO / PECR — transactional
> emails about a service you actually provided are fine, but you
> still owe a clear opt-out. The Google Form does this cleanly.

---

## Step 4 — WhatsApp nudge (72h after done, no click)

We can't compose a free-form WhatsApp message from Apps Script without
paying Twilio. So this step is **operator-tap** — the script opens
a prefilled `wa.me/` link and emails the operator a one-tap button.

Add to `autoReviewRequest` (runs hourly):

```javascript
// Inside the same loop, after the email block:
if (hrs >= 72 && hrs < 96 && r[25] == 1 && !r[28]) {  // 72-96h, 1st email sent, no WhatsApp yet
  var msg = "Hi " + r[1].split(" ")[0] + " 👋  No rush at all — but if you've "
          + "got 30 secs, a Google review would really help us: " + reviewLink
          + "\n\nThanks so much! 🙏";
  var url = "https://wa.me/" + String(r[2]).replace(/\D/g, "")
          + "?text=" + encodeURIComponent(msg);

  MailApp.sendEmail(Session.getActiveUser().getEmail(),
    "📲 WhatsApp review nudge ready: " + r[1],
    "Tap to send:\n\n" + url);

  sheet.getRange(i + 1, 29).setValue("READY");   // col AC
}
```

You tap the link, WhatsApp Business opens with the message pre-filled, hit send. **10 seconds per customer.**

> **Why no auto-send?** Sending marketing-style WhatsApp messages
> outside the 24h customer service window violates WhatsApp Commerce
> Policy and can get the business number banned. The tap-to-send
> workaround is the only safe free option.

---

## Step 5 — Email 2 (7 days, manual review before send)

**Never auto-send the second email.** By day 7, you've got one of four
signals:

| Signal | Action |
|---|---|
| Customer clicked the review link in Email 1 | They're done. Don't send anything. |
| Customer replied to the email with negative feedback | **Different problem** — handle first, never ask for a review after a complaint |
| Customer clicked the unsubscribe link | Don't send |
| None of the above | Send Email 2 by hand, after skimming the original clean's end-of-job report |

Email 2 lives in `Templates` sheet as `review_t2` — a softer second
ask:

**Subject:** `Last ask, promise — Google review when you get a sec?`

**Body (excerpt):**

```
Totally understand if life's been busy. If you do find a spare moment,
this 30-sec link still does us a huge favour:

{reviewLink}

If anything about the clean wasn't right and you'd rather tell us
than the internet, just reply to this email and we'll sort it.

{ownerName}
```

Operator fires this by setting a dropdown in column AD = "Send T2",
which the next script run detects and sends + clears.

---

## Step 6 — Detect "they reviewed" (best-effort)

There's no Google API for "did this person leave a review". Pragmatic
proxies:

1. **Link click on Email 1** — track via Google Form (the unsubscribe
   form is one, but you can build a one-pixel tracking link via
   `https://www.google.com/url?q={reviewLink}&url=...` — the redirect
   hop lets you log clicks in a sheet via Apps Script `doGet` webhook
   on a Google Apps Script web app)
2. **Manual confirmation** — operator checks GBP once a week, sees the
   review, sets column Z (`reviewed_at`) to today's date
3. **Reply detection** — if the customer replies to Email 1 (even just
   "done!"), that's a soft signal — operator marks reviewed

When Z is set, the loop skips the row forever.

---

## Capping rules (don't pester)

| Cap | Setting | Where |
|---|---|---|
| Max 1 review request per 60 days per customer | Column AE `lastRequestDate`; skip if `now - AE < 60 days` | `autoReviewRequest` |
| Skip if score ≤ 6 was logged in Testimonials sheet | Cross-reference `Testimonials!A:F` by email | `autoReviewRequest` |
| Skip if customer replied with a complaint to any email | Manual flag column AF = "COMPLAINT" | `onEdit` quick-set |
| Stop after 2 automated sends total per job | Column Y = `nudgesSent`; max 2 | `autoReviewRequest` |

---

## Compliance checklist (UK)

- [ ] Review link is the official GBP short link (not a third-party review site)
- [ ] Email contains a working unsubscribe (the Google Form opt-out)
- [ ] No incentive offered in exchange for a review (Google's policy + CMA rule)
- [ ] No review gating — we ask every customer regardless of expected score (we just don't *send* the email if a complaint is logged)
- [ ] WhatsApp nudge is tap-to-send, not auto-blast
- [ ] Negative-feedback customers are removed from the review funnel (manual flag, but documented)

---

## Acceptance checklist

- [ ] GBP short review link saved in `Settings!B2`
- [ ] Unsubs Google Form created and link saved in `Settings!B3`
- [ ] Templates `review_t1` and `review_t2` added to `Templates` sheet
- [ ] `onEdit` trigger installed
- [ ] `autoReviewRequest` trigger installed, hourly
- [ ] First flow tested end-to-end with a fake row (`V=DONE`, time-travel `W` to 25h ago, run `autoReviewRequest` manually)
- [ ] WhatsApp tap-to-send email template looks right on iPhone Mail
- [ ] Capping rules coded and tested
- [ ] Weekly GBP check added to operator checklist (Mondays, 5 min)
