# Booking System — Pristine Cleaning Crew Croydon

End-to-end booking flow built on **free tools** (Google Form + Google Calendar + Gmail + WhatsApp). No monthly software cost, no Typeform paywall. Total setup time: **~90 minutes**.

---

## 1. Tool stack (and why)

| Layer | Tool | Why this one |
|---|---|---|
| Form / intake | **Google Form** | Free, unlimited responses, native Google integration, no per-response caps like Typeform's free tier (10 fields / 10 responses/mo) |
| Scheduling | **Google Calendar** ("Prestige Jobs" calendar) | Free, syncs to phone, conflicts blocked automatically |
| Automation | **Google Apps Script** (inside Google Workspace) | Free, no Make.com / Zapier ops cost, runs on form submit |
| Notifications | **Gmail** (auto via Apps Script) | Already on the business Gmail |
| SMS reminders | **WhatsApp Business** (free) | UK customers prefer WhatsApp; no Twilio cost |
| Records | **Google Sheet** ("Customer Pipeline") | Free CRM, easy to filter, exports anywhere |

> **Skip Typeform.** Free Typeform caps at 10 fields — we need 12+. Paywall starts at ~£25/mo. Google Form does everything we need.

---

## 2. Build the booking form (Google Form)

**Form title:** `Book a Clean — Pristine Cleaning Crew Croydon`

**Form description (top of form, copy-paste):**
> Thanks for choosing Pristine Cleaning Crew. This takes ~2 minutes. We'll confirm your slot by email within 1 working hour and send a WhatsApp reminder the day before.

### Questions — exact order and settings

| # | Question text | Type | Required | Notes |
|---|---|---|---|---|
| 1 | Your full name | Short answer | ✅ | |
| 2 | Mobile number (for WhatsApp reminders) | Short answer | ✅ | Validation: regex `^(\+44|07)\d{9}$` |
| 3 | Email address | Short answer | ✅ | |
| 4 | Full address including postcode | Paragraph | ✅ | Add helper text: "Include the flat/house number, street, and full postcode so we can quote accurately." |
| 5 | Property type | Dropdown | ✅ | Options: `1-bed flat`, `2-bed flat`, `3-bed flat`, `2-bed house`, `3-bed house`, `4-bed house`, `5+ bed house`, `Studio`, `Other` |
| 6 | Number of bedrooms | Dropdown | ✅ | `Studio / 0`, `1`, `2`, `3`, `4`, `5+` |
| 7 | Number of bathrooms | Dropdown | ✅ | `1`, `2`, `3`, `4+` |
| 8 | Approximate property size (sq ft) | Short answer | ❌ | Optional — only if they know it; helps on quote disputes |
| 9 | Type of clean | Multiple choice | ✅ | `One-off deep clean`, `Regular weekly`, `Fortnightly`, `Monthly`, `End of tenancy`, `After builders / renovation` |
| 10 | Preferred day & time | Multiple choice | ✅ | `Mon AM`, `Mon PM`, `Tue AM`, `Tue PM`, `Wed AM`, `Wed PM`, `Thu AM`, `Thu PM`, `Fri AM`, `Fri PM`, `Sat AM`, `Sat PM` (skip Sun) |
| 11 | How do we access the property? | Multiple choice | ✅ | `I'll be home`, `Key safe / lockbox`, `Spare key with neighbour`, `Other (tell us below)` |
| 12 | **If key safe** — code & location | Paragraph | ❌ | Helper text: "E.g. 'Code 1234, on the drainpipe to the right of the front door.'" |
| 13 | Any pets? | Multiple choice | ❌ | `None`, `Dog(s)`, `Cat(s)`, `Other` + "tell us about temperament" follow-up |
| 14 | Anything we should know? (allergies, alarm code, parking, areas to focus on, areas to skip) | Paragraph | ❌ | Helper text: "Use this for anything — hoovering noise windows, which floor is the office, fragile items, etc." |
| 15 | How did you hear about us? | Dropdown | ❌ | `Google`, `Nextdoor`, `Facebook`, `Instagram`, `Word of mouth`, `Leaflet`, `Other` — tracks which channel converts |

### Form settings (gear icon)
- ☑ Collect email addresses (auto — backup if Q3 mistyped)
- ☑ Limit to 1 response (sign-in required) — optional, leave OFF for max conversion
- ☑ Show progress bar
- ☑ Confirmation message: `✅ Booked! Check your email — confirmation arrives in 1 working hour. We'll WhatsApp the day before.`

---

## 3. Send responses to Google Sheet (1 click)

In the Form: **Responses → green Sheets icon → "Create a new spreadsheet"**. Name it `Customer Pipeline`. This is now your CRM.

Add a sheet tab called `Jobs` (auto-created on first form submit).

---

## 4. Auto-create a Google Calendar event on submission

In the Google Sheet `Customer Pipeline`, click **Extensions → Apps Script**, paste the following, save as `autoBook`, and set a trigger: **From spreadsheet → On form submit**.

```javascript
function autoBook(e) {
  var sheet = e.range.getSheet();
  var row = e.range.getRow();
  var data = sheet.getRange(row, 1, 1, sheet.getLastColumn()).getValues()[0];

  // Column map — match your form question order + timestamp col A
  var name        = data[1];
  var mobile      = data[2];
  var email       = data[3];
  var address     = data[4];
  var propType    = data[5];
  var bedrooms    = data[6];
  var bathrooms   = data[7];
  var size        = data[8];
  var cleanType   = data[9];
  var slot        = data[10];
  var access      = data[11];
  var keySafe     = data[12];
  var pets        = data[13];
  var notes       = data[14];

  // 1) Create calendar event (next available matching slot — 4-hour window)
  var cal = CalendarApp.getCalendarById("YOUR_BUSINESS_EMAIL@gmail.com"); // CHANGE
  var start = nextSlotStart(slot);     // helper below
  var end   = new Date(start.getTime() + estimateDuration(bedrooms, cleanType) * 60000);

  var event = cal.createEvent(
    "🧹 " + name + " — " + cleanType + " (" + bedrooms + " bed, " + bathrooms + " bath)",
    start, end,
    {
      location: address,
      description:
        "Phone: " + mobile + "\n" +
        "Email: " + email + "\n" +
        "Property: " + propType + " · " + bedrooms + " bed · " + bathrooms + " bath" +
        (size ? " · " + size + " sq ft" : "") + "\n" +
        "Access: " + access + (keySafe ? "\nKey safe: " + keySafe : "") + "\n" +
        "Pets: " + (pets || "None") + "\n\n" +
        "Notes:\n" + (notes || "—") + "\n\n" +
        "Lead source row: " + row
    }
  );

  // 2) Mark row as booked + write event ID
  sheet.getRange(row, 17).setValue("BOOKED");     // col Q
  sheet.getRange(row, 18).setValue(event.getId()); // col R

  // 3) Send confirmation email
  MailApp.sendEmail({
    to: email,
    subject: "Your Pristine Cleaning Crew booking — " + cleanType + " on " +
             Utilities.formatDate(start, "Europe/London", "EEE d MMM, h:mm a"),
    htmlBody: confirmationEmail(name, address, start, end, cleanType)
  });

  // 4) Log
  Logger.log("Booked row " + row + " → event " + event.getId());
}

// --- helpers ---
function estimateDuration(bedrooms, cleanType) {
  var base = ({ "Studio / 0": 90, "1": 120, "2": 150, "3": 180, "4": 240, "5+": 300 })[bedrooms] || 180;
  if (cleanType === "One-off deep clean") base *= 1.4;
  if (cleanType === "End of tenancy")     base *= 1.6;
  if (cleanType === "After builders / renovation") base *= 2.0;
  return base;
}

function nextSlotStart(slot) {
  // slot like "Mon AM" — find next occurrence, AM = 09:00, PM = 14:00
  var dayMap = { "Mon": 1, "Tue": 2, "Wed": 3, "Thu": 4, "Fri": 5, "Sat": 6 };
  var parts = slot.split(" ");
  var targetDow = dayMap[parts[0]];
  var hour = parts[1] === "AM" ? 9 : 14;
  var now = new Date();
  var d = new Date(now);
  d.setDate(d.getDate() + ((targetDow + 7 - now.getDay()) % 7 || 7));
  d.setHours(hour, 0, 0, 0);
  return d;
}
```

**Before saving: replace `YOUR_BUSINESS_EMAIL@gmail.com` with the real Gmail.**

---

## 5. Set the trigger

In Apps Script editor: ⏰ clock icon → **Add Trigger**:
- Choose function: `autoBook`
- Event source: **From spreadsheet**
- Event type: **On form submit**

Save → authorize with the business Gmail.

---

## 6. Confirmation email template (auto-sent)

```html
Subject: Your Pristine Cleaning Crew booking — {cleanType} on {day} {date}

Hi {firstName},

Thanks for booking Pristine Cleaning Crew — we've got you down for:

  📅 {day} {date}, arriving between {arrivalWindow}
  🏠 {address}
  ✨ {cleanType} ({bedrooms} bed · {bathrooms} bath)

A few things while you wait:

1. **You don't need to be home.** Most Croydon customers give us a key
   safe code or leave a key with a neighbour — just confirm yours
   on WhatsApp if we don't have it yet.

2. **The night before**, we'll WhatsApp you a reminder and a 30-min
   arrival window. Reply directly on WhatsApp if anything changes
   (parking, alarm code, pet arrival).

3. **What to expect on the day** — full arrival walkthrough, a quote
   if anything's different from the form, and a written end-of-job
   report with photos if you'd like them.

If you need to reschedule, just reply to this email — no charge with
24h notice.

Cheers,
{ownerName}
Pristine Cleaning Crew Croydon
📞 {phone}  ·  💬 WhatsApp: {whatsapp}
```

---

## 7. WhatsApp reminder (24h before — manual or via scheduled Apps Script)

> WhatsApp Business doesn't allow auto-sending outside the 24h customer-service window without a paid API. The cheapest reliable path is **a free scheduled Apps Script that drafts a message and pops up a notification on your phone** so you tap to send. Takes 5 seconds.

### Template (copy into WhatsApp Business → Business tools → Message templates → name it `clean_reminder_24h`)

```
Hi {firstName} 👋

Quick reminder — Pristine Cleaning Crew tomorrow:

🗓  {day} {date}
🕘  Arrival window: {arrivalWindow}
🏠  {addressShort}

Reply YES to confirm, or let us know if anything's changed
(parking, alarm code, pets, key safe code).

Thanks!
{ownerName}
```

### Free send-it-yourself trigger

In Apps Script, add a **time-driven trigger** running hourly. For each `BOOKED` job whose start time is between 23h and 25h away and not yet reminded:

```javascript
function sendReminders() {
  var sheet = SpreadsheetApp.openById("SHEET_ID").getSheetByName("Jobs");
  var rows  = sheet.getDataRange().getValues();
  var now   = new Date();
  for (var i = 1; i < rows.length; i++) {
    var r = rows[i];
    if (r[16] !== "BOOKED" || r[19] === "REMINDED") continue; // cols Q, T
    var start = new Date(r[20]);  // col U (if you add a start datetime col)
    var hrs = (start - now) / 36e5;
    if (hrs > 23 && hrs < 25) {
      // Open WhatsApp Business deep-link with prefilled message
      var url = "https://wa.me/" + r[2].replace(/\D/g, "") +
                "?text=" + encodeURIComponent(reminderText(r));
      // Email yourself the link so you can tap-send
      MailApp.sendEmail(Session.getActiveUser().getEmail(),
        "📲 WhatsApp reminder ready: " + r[1],
        "Tap to send: " + url);
      sheet.getRange(i + 1, 20).setValue("REMINDED");
    }
  }
}
```

(You'll need a `start` datetime column — derive it from the calendar event ID in col R using `CalendarApp.getEventById().getStartTime()`.)

---

## 8. Admin "today's jobs" view

In the `Customer Pipeline` sheet, add a second tab called `Today` with this formula in A1:

```
=QUERY(Jobs!A:U, "SELECT B,C,D,E,J,Q WHERE Q='BOOKED' AND U>=TODAY() AND U<TODAY()+1", 1)
```

Add a third tab `This Week` with:

```
=QUERY(Jobs!A:U, "SELECT B,C,D,E,J,Q,U WHERE Q='BOOKED' AND U>=TODAY() AND U<TODAY()+7 ORDER BY U", 1)
```

---

## 9. What "done" looks like

- [ ] Google Form built and embedded on the website (or linked via bit.ly)
- [ ] Customer Pipeline sheet created from form responses
- [ ] `autoBook` Apps Script installed + trigger set
- [ ] Calendar event auto-created for every new submission
- [ ] Confirmation email lands in inbox within 1 minute of submit
- [ ] WhatsApp template `clean_reminder_24h` approved in Business app
- [ ] 24h reminder trigger installed and tested with a fake row
- [ ] `Today` and `This Week` views populate

Total monthly cost: **£0**.
