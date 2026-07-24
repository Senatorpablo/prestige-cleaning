#!/usr/bin/env python3
"""
Pristine Cleaning Crew — Review Request Automation
Send automated Google review request emails/SMS 24hrs after service.
Track who has been asked (don't double-ask), and follow up if not reviewed within 7 days.
"""

import os
import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import smtplib
from email.mime.text import MIMEText

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "customers" / "reviews.db"

# Email config — set these as env vars for security
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "hello@prestigecleaning.co.uk")
SMTP_PASS = os.getenv("SMTP_PASS", "")  # Gmail App Password
OWNER_PHONE = os.getenv("OWNER_PHONE", "+447XXXXXXXXX")

# Your Google review link (from GBP dashboard)
# Format: https://search.google.com/local/writereview?placeid=<YOUR_PLACE_ID>
GOOGLE_REVIEW_LINK = os.getenv(
    "GOOGLE_REVIEW_LINK",
    "https://search.google.com/local/writereview?placeid=YOUR_PLACE_ID"
)

# ---------------------------------------------------------------------------
# DATABASE
# ---------------------------------------------------------------------------
def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            address TEXT,
            service_date DATE,
            service_type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS review_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            channel TEXT,  -- 'email' or 'sms'
            status TEXT DEFAULT 'sent',  -- 'sent', 'reviewed', 'opted_out', 'bounced'
            follow_up_count INTEGER DEFAULT 0,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS referrals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            referrer_id INTEGER,
            referee_name TEXT,
            referee_contact TEXT,
            booked BOOLEAN DEFAULT 0,
            credited BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (referrer_id) REFERENCES customers(id)
        )
    """)
    conn.commit()
    return conn

# ---------------------------------------------------------------------------
# EMAIL TEMPLATES
# ---------------------------------------------------------------------------
REVIEW_EMAIL_SUBJECT = "Quick favour? Takes 30 seconds."
REVIEW_EMAIL_BODY = """Hi {name},

Hope you're still enjoying the [sparkling kitchen / clean home / fresh bathroom] from {service_date}!

Quick favour — if you've got 30 seconds, a Google review would mean the world to us. We're a new business in Croydon and every review helps us reach more people who need a reliable, thorough clean.

It literally takes 30 seconds:

👉 {review_link}

Just hit the stars, write a sentence or two about your experience, and you're done. No minimum length — even "Great service, would recommend" is gold.

As a thank you, anyone who refers a friend or neighbour gets £10 off their next clean. Just have them mention your name when they book.

Thanks so much for your support.

— Dawn
Pristine Cleaning Crew
{phone}
"""

REVIEW_FOLLOWUP_BODY = """Hi {name},

Just a gentle nudge on the Google review I mentioned — no pressure at all, but if you did mean to leave one and it slipped through the cracks, here's the link again:

👉 {review_link}

Totally understand if life's been busy. Either way, thanks for booking with us — really appreciate it.

— Dawn
"""

# ---------------------------------------------------------------------------
# CORE FUNCTIONS
# ---------------------------------------------------------------------------
def add_customer(conn, name, email, phone, address, service_date, service_type):
    """Log a customer after a job is complete."""
    c = conn.cursor()
    c.execute("""
        INSERT INTO customers (name, email, phone, address, service_date, service_type)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, email, phone, address, service_date, service_type))
    conn.commit()
    return c.lastrowid

def send_review_email(customer):
    """Send review request via email."""
    if not SMTP_PASS:
        return {"status": "skipped", "reason": "no_smtp_password"}

    if not customer.get("email"):
        return {"status": "skipped", "reason": "no_email"}

    msg = MIMEText(REVIEW_EMAIL_BODY.format(
        name=customer["name"].split()[0],
        service_date=customer["service_date"],
        service_type=customer.get("service_type", "clean"),
        review_link=GOOGLE_REVIEW_LINK,
        phone=OWNER_PHONE,
    ))
    msg["Subject"] = REVIEW_EMAIL_SUBJECT
    msg["From"] = SMTP_USER
    msg["To"] = customer["email"]

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        return {"status": "sent", "channel": "email"}
    except Exception as e:
        return {"status": "error", "error": str(e)}

def send_review_sms(customer):
    """Send review request via SMS using a placeholder (integrate Twilio in production)."""
    if not customer.get("phone"):
        return {"status": "skipped", "reason": "no_phone"}
    # TODO: integrate Twilio when account is set up
    # For now, return the SMS text ready for manual sending
    sms = (
        f"Hi {customer['name'].split()[0]}, thanks for choosing Pristine Cleaning Crew! "
        f"If you enjoyed the clean, a quick Google review would help us loads: {GOOGLE_REVIEW_LINK} "
        f"Reply STOP to opt out."
    )
    return {"status": "manual_required", "sms": sms, "to": customer["phone"]}

def process_due_review_requests(conn):
    """Find customers who had a service 24-48hrs ago and haven't been asked yet."""
    c = conn.cursor()
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    today = datetime.now().strftime("%Y-%m-%d")

    # Customers who finished 24-48hrs ago and haven't had a review request
    c.execute("""
        SELECT c.id, c.name, c.email, c.phone, c.service_date, c.service_type
        FROM customers c
        LEFT JOIN review_requests r ON c.id = r.customer_id
        WHERE c.service_date IN (?, ?)
        AND r.id IS NULL
    """, (yesterday, today))

    due = c.fetchall()
    results = []
    for row in due:
        customer = {
            "id": row[0], "name": row[1], "email": row[2], "phone": row[3],
            "service_date": row[4], "service_type": row[5]
        }
        # Prefer email, fall back to SMS
        if customer["email"]:
            result = send_review_email(customer)
            channel = "email"
        elif customer["phone"]:
            result = send_review_sms(customer)
            channel = "sms"
        else:
            result = {"status": "no_contact"}
            channel = None

        if channel:
            c.execute("""
                INSERT INTO review_requests (customer_id, channel, status)
                VALUES (?, ?, ?)
            """, (customer["id"], channel, result["status"]))
            conn.commit()

        results.append({"customer": customer["name"], "result": result})

    return results

def process_follow_ups(conn):
    """Customers asked 7 days ago who haven't reviewed — gentle nudge."""
    c = conn.cursor()
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    c.execute("""
        SELECT c.id, c.name, c.email, c.service_date
        FROM customers c
        JOIN review_requests r ON c.id = r.customer_id
        WHERE DATE(r.sent_at) = ? AND r.status = 'sent' AND r.follow_up_count = 0
    """, (week_ago,))

    due = c.fetchall()
    results = []
    for row in due:
        customer = {"id": row[0], "name": row[1], "email": row[2], "service_date": row[3]}
        # Send follow-up
        msg = MIMEText(REVIEW_FOLLOWUP_BODY.format(
            name=customer["name"].split()[0],
            review_link=GOOGLE_REVIEW_LINK,
        ))
        msg["Subject"] = "Did you get a chance to leave a review?"
        msg["From"] = SMTP_USER
        msg["To"] = customer["email"]

        try:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_USER, SMTP_PASS)
                server.send_message(msg)
            c.execute("""
                UPDATE review_requests SET follow_up_count = follow_up_count + 1
                WHERE customer_id = ? AND status = 'sent'
            """, (customer["id"],))
            conn.commit()
            results.append({"customer": customer["name"], "status": "follow_up_sent"})
        except Exception as e:
            results.append({"customer": customer["name"], "status": "error", "error": str(e)})

    return results

# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    print("=== Pristine Cleaning Crew — Review Request Manager ===\n")
    conn = init_db()

    # Process due requests (24-48hrs after service)
    due_results = process_due_review_requests(conn)
    print(f"📧 New review requests sent: {len(due_results)}")
    for r in due_results:
        print(f"  - {r['customer']}: {r['result']['status']}")

    # Process 7-day follow-ups
    follow_up_results = process_follow_ups(conn)
    print(f"\n🔄 7-day follow-ups sent: {len(follow_up_results)}")
    for r in follow_up_results:
        print(f"  - {r['customer']}: {r['status']}")

    # Summary stats
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM customers")
    total = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM review_requests WHERE status = 'sent'")
    sent = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM review_requests WHERE status = 'reviewed'")
    reviewed = c.fetchone()[0]

    print(f"\n📊 Stats:")
    print(f"  Total customers: {total}")
    print(f"  Review requests sent: {sent}")
    print(f"  Reviews received: {reviewed}")
    if sent > 0:
        rate = reviewed / sent * 100
        print(f"  Conversion rate: {rate:.1f}%")

if __name__ == "__main__":
    main()
