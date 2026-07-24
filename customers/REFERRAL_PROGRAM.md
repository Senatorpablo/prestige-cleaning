# Referral Program — Pristine Cleaning Crew Croydon

**Mechanic:** Refer a neighbour, get **£10 off** your next clean. They get £10 off their first clean. No cap, no expiry, no gimmicks.

---

## Why this mechanic (and not a fancier one)

| Idea | Verdict |
|---|---|
| £10 off both sides | ✅ Simple, immediate, low cognitive load. Conversion driver. |
| £25 off both sides | ❌ Cuts margin too deep on small first cleans |
| "% off next clean" | ❌ Variable value confuses customers |
| "Free clean after 5 referrals" | ❌ Slow reward, loses the impulse |
| Tiered (gold/silver/bronze) | ❌ Operator overhead isn't worth it at our volume |
| Cash via bank transfer | ❌ Tax / accounting pain — discount on next invoice is cleaner |
| Gift cards / vouchers | ❌ Commission on top, customer has to remember to use it |

**£10/£10 with the discount applied at invoice time is the highest-conversion, lowest-friction option for a one-person Croydon operation.** It also has a natural self-cap: each £10 costs us maybe 30 minutes of cleaner time, which is cheap relative to the customer lifetime value.

---

## The customer-facing version (one paragraph, no T&Cs needed in the marketing)

> **Refer a neighbour, get £10 off.**
> Know someone in Croydon who'd like a clean? Share your link. When
> they book and finish their first clean, **you both get £10 off**.
> No cap. No expiry.

**Where the link goes:** `https://prestigecleaning.example/r/{uniqueCode}` — a redirect to the booking form, but the unique code is captured in a hidden URL parameter and written to a `Referrals` sheet.

---

## The tracking sheet — exact layout

**Sheet name:** `Referrals` in the `Customer Pipeline` workbook.

### Tab 1: `Links` — one row per referrer

| A: referrerCode | B: referrerName | C: referrerEmail | D: referrerMobile | E: createdAt | F: totalInvites | G: totalConverted | H: totalCreditEarned (£) | I: totalCreditRedeemed (£) | J: lastInviteAt |
|---|---|---|---|---|---|---|---|---|---|
| SAR-SHA-01 | Sarah Khan | sarah.k@example.com | +4477… | 2025-01-14 | 4 | 2 | 20 | 10 | 2025-03-02 |

**How the referrer code is built:** `{first4lettersOfSurname}-{first4lettersOfNeighbourhood}-{NN}` (e.g. `KHAN-SOUT-01`). Pad to 4 chars, uppercase, strip non-alpha. Increment NN per (surname + neighbourhood) pair.

### Tab 2: `Referrals` — one row per share event

| A: sharedAt | B: referrerCode | C: refereeName | D: refereeEmail | E: refereeMobile | F: refereeAddress | G: refereePostcode | H: status | I: firstCleanDate | J: creditTriggeredAt | K: referrerCreditId | L: refereeCreditId |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2025-01-14 11:22 | KHAN-SOUT-01 | Jane Smith | jane@example.com | +4477… | 14 Beech Rd | CR0 6AB | CONVERTED | 2025-02-03 | 2025-02-03 17:05 | C-001 | C-002 |

**Status values:**
- `CLICKED` — referee opened the link
- `BOOKED` — referee filled in the booking form (matched by email or mobile)
- `CLEANED` — referee's first clean marked DONE
- `CONVERTED` — both credits applied (this is what triggers the £10/£10)
- `EXPIRED` — clicked but never booked within 90 days
- `INVALID` — same person as referrer, or duplicate, or self-referral signal

### Tab 3: `Credits` — running ledger of £10 vouchers

| A: creditId | B: customerEmail | C: customerName | D: amount (£) | E: sourceReferralId | F: issuedAt | G: expiresAt | H: appliedToInvoiceId | I: appliedAt | J: status |
|---|---|---|---|---|---|---|---|---|---|
| C-001 | sarah.k@example.com | Sarah Khan | 10 | R-0042 | 2025-02-03 | 2026-02-03 | INV-2025-02-15 | 2025-02-15 | USED |
| C-002 | jane@example.com | Jane Smith | 10 | R-0042 | 2025-02-03 | 2026-02-03 | | | ACTIVE |

**Status values:** `ACTIVE` (issued, not yet used), `USED` (deducted from an invoice), `EXPIRED` (past expiry, voided), `CANCELLED` (refunded on a refund scenario).

**Default expiry:** 12 months from issue. Long enough that nobody feels cheated; short enough that the ledger doesn't grow forever.

---

## Apps Script — generate a referrer code + link on first ask

The trigger: any of these events creates a `Links` row if the customer doesn't already have one:
- First clean marked DONE
- Customer replies to Email 5 (30-day pulse) with interest
- Operator manually creates one in the sheet

```javascript
function createReferrerCode(customerName, email, mobile, neighbourhood) {
  var sheet = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Links");
  var rows = sheet.getDataRange().getValues();
  // De-dupe by email
  for (var i = 1; i < rows.length; i++) {
    if (rows[i][2] === email) return rows[i][0];   // return existing code
  }
  var surname = customerName.split(" ").slice(-1)[0].toUpperCase().replace(/[^A-Z]/g, "").padEnd(4, "X").slice(0, 4);
  var nbh     = (neighbourhood || "CROY").toUpperCase().replace(/[^A-Z]/g, "").padEnd(4, "X").slice(0, 4);
  var nn      = 1;
  for (var j = 1; j < rows.length; j++) {
    var m = rows[j][0].match(new RegExp("^" + surname + "-" + nbh + "-(\\d+)$"));
    if (m) nn = Math.max(nn, parseInt(m[1]) + 1);
  }
  var code = surname + "-" + nbh + "-" + ("0" + nn).slice(-2);
  sheet.appendRow([code, customerName, email, mobile, new Date(), 0, 0, 0, 0, ""]);
  return code;
}

function referralLink(code) {
  return "https://prestigecleaning.example/r/" + code;
}
```

---

## Apps Script — match a referee to a referrer (booking form hook)

When a booking form comes in (`autoBook` from `BOOKING_SYSTEM.md`), check the `Referrals` sheet for any row in `CLICKED` or `BOOKED` state matching the new customer's email or mobile:

```javascript
function matchReferral(name, email, mobile) {
  var sh = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Referrals");
  var rows = sh.getDataRange().getValues();
  for (var i = rows.length - 1; i >= 1; i--) {
    var r = rows[i];
    if (r[7] !== "CLICKED" && r[7] !== "BOOKED") continue;
    if (r[3] === email || r[4] === mobile) {
      sh.getRange(i + 1, 8).setValue("BOOKED");      // col H
      return r[1];                                    // referrerCode
    }
  }
  return null;
}
```

Call this inside `autoBook` after extracting the email/mobile. If it returns a code, attach it to the new job row in `Jobs` column AG = `referredBy`.

---

## Apps Script — trigger both £10 credits on first clean completion

Inside `onEdit` (the same one that handles review requests), when column V flips to DONE, check if it's the customer's first clean and they have a referrer. If yes, mint two credit rows and update statuses.

```javascript
function maybeIssueReferralCredits(row) {
  var sheet = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Jobs");
  var data = sheet.getRange(row, 1, 1, sheet.getLastColumn()).getValues()[0];
  var email = data[3];
  var referrerCode = data[32];   // col AG
  if (!referrerCode) return;     // not a referred customer

  // Idempotency — only fire once per referee
  var credits = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Credits");
  var existing = credits.getDataRange().getValues();
  for (var i = 1; i < existing.length; i++) {
    if (existing[i][4] === ("R-" + row)) return;    // already issued for this referral
  }

  var refs   = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Referrals");
  var links  = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Links");
  var refRows = refs.getDataRange().getValues();
  var refId   = "";
  var referrerEmail = "";
  var refereeName   = data[1];
  for (var j = 1; j < refRows.length; j++) {
    if (refRows[j][1] === referrerCode && refRows[j][2] === email) {
      refId = "R-" + j;
      refRows[j][7] = "CONVERTED";
      refRows[j][9] = new Date();
      refs.getRange(j + 1, 8).setValue("CONVERTED");
      refs.getRange(j + 1, 10).setValue(new Date());
    }
  }
  var linkRows = links.getDataRange().getValues();
  for (var k = 1; k < linkRows.length; k++) {
    if (linkRows[k][0] === referrerCode) {
      referrerEmail = linkRows[k][2];
      links.getRange(k + 1, 8).setValue(linkRows[k][7] + 10);  // totalCreditEarned
      links.getRange(k + 1, 7).setValue(linkRows[k][6] + 1);   // totalConverted
    }
  }

  var nextCreditId = "C-" + (credits.getLastRow());
  var expiry = new Date(); expiry.setFullYear(expiry.getFullYear() + 1);
  credits.appendRow([nextCreditId,    referrerEmail, "", 10, refId, new Date(), expiry, "", "", "ACTIVE"]);
  credits.appendRow([nextCreditId + 1, email,         refereeName, 10, refId, new Date(), expiry, "", "", "ACTIVE"]);

  // Email both customers
  var tpl = template("referral_credit");
  MailApp.sendEmail({ to: referrerEmail, subject: "🎉  £10 credit — your referral cleaned!",
    htmlBody: tpl.html.replace(/{firstName}/g, "there").replace(/{amount}/g, "10") });
  MailApp.sendEmail({ to: email, subject: "🎉  £10 off your first clean — welcome!",
    htmlBody: tpl.html.replace(/{firstName}/g, refereeName.split(" ")[0]).replace(/{amount}/g, "10") });
}
```

---

## Email template (`referral_credit` in `Templates` sheet)

**Subject:** `🎉 £10 credit in your account — thanks for the love`

```html
<p>Hi {firstName},</p>

<p>{name}'s first Pristine Cleaning Crew is done — and that means
  <strong>£10 is in your account</strong>, ready to knock off your
  next clean.</p>

<p>It'll show up automatically on your next invoice. You can keep
  stacking them — every successful referral is another £10.</p>

<p>Want to share with someone else? Your link:</p>
<p style="background:#f4f4f4;padding:12px;border-radius:6px;
          font-family:monospace;">{referralLink}</p>

<p>Thanks for being part of the business 🙏</p>
<p>{ownerName}</p>
```

---

## Discount application — at invoice time

**Where the discount lands:** the existing invoice template (Google Docs template → PDF) gets a new line:

```
Subtotal                                £80.00
Referral credit applied (C-001)         −£10.00
                                      ─────────
Total                                    £70.00
   (Credit remaining: £0)
```

At invoice-generation time, the script:
1. Looks up `Credits` for the customer's email, status `ACTIVE`, oldest first
2. Greedy-applies up to the invoice subtotal
3. Marks the credit rows `USED` with the invoice ID
4. Updates `Links!I` (totalCreditRedeemed)

If credit exceeds invoice, the remainder stays `ACTIVE` with a new expiry 12 months out (rolling).

---

## What stops abuse

| Risk | Mitigation |
|---|---|
| Customer refers themselves with a second email | Apps Script rejects matches where `refereeEmail == referrerEmail` |
| Customer creates 5 fake referrals | No credit until the referee's first clean is **marked DONE** — operator review catches fakes |
| Referee books but cancels before the clean | Status stays at `BOOKED`; credit never triggers; no clawback needed |
| Credit applied twice by mistake | Credit ledger row has unique `creditId`; operator eyeballs the invoice before sending |
| Referee complains about the clean and gets a refund | Operator cancels the `ACTIVE` credit before it can be used; if already used, leave it (the customer is gone anyway, write off the £10) |
| Referrer churns and demands cash payout | T&Cs explicitly say credit only, no cash equivalent — covered in the next section |

---

## T&Cs (one short paragraph, link from every email + the program page)

```
Pristine Cleaning Crew Referral Program — Terms

• Both referrer and referee receive £10 off their next clean.
• The referee's £10 is applied to their first clean invoice. The
  referrer's £10 is applied to the next clean they book after the
  referee's first clean is completed.
• A "clean" is one booked visit. Failed/cancelled cleans don't
  qualify.
• £10 credits are discounts, not cash. No cash equivalent will be
  paid under any circumstances.
• £10 credits expire 12 months after issue.
• Self-referrals (same person, same household, same payment method)
  don't qualify.
• The program can be paused or changed with 30 days' notice to active
  referrers. Already-issued credits are honoured.
• Pristine Cleaning Crew reserves the right to revoke credits obtained
  through abuse.
```

---

## KPIs to track (in `Referrals` pivot table)

| KPI | Target |
|---|---|
| % of completed customers who share their link at least once | ≥ 30% |
| Referee → referred-customer conversion (clicked → first clean) | ≥ 15% |
| Referrals per active customer per year | ≥ 1.5 |
| New customers from referral channel (per month) | Track as `Lead Source = REFERRAL` from form Q15 |
| Cost of program as % of revenue | ~3% (1 referral per customer per 9 months × £10 / £80 invoice) |

---

## Marketing surfaces where the link lives

- [ ] Email signature (every email)
- [ ] End-of-job report footer
- [ ] WhatsApp Business "quick reply" message after every clean
- [ ] Printed leaflet given to one-off deep-clean customers (highest-conversion segment)
- [ ] Onboarding email 5 (30-day pulse — already templated)
- [ ] Postcard drop to a single Croydon ward per quarter (referral link with QR)

---

## Acceptance checklist

- [ ] `Referrals`, `Links`, `Credits` tabs created with headers above
- [ ] Apps Script functions added: `createReferrerCode`, `matchReferral`, `maybeIssueReferralCredits`
- [ ] `onEdit` calls `maybeIssueReferralCredits` when V → DONE
- [ ] Invoice template updated with referral credit line
- [ ] T&Cs page on website
- [ ] First 5 referrer codes generated and shared with the friendliest 5 customers
- [ ] Backlog of `BOOKED` jobs searched for matches with existing `CLICKED` referrals
