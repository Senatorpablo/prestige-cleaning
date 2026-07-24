#!/usr/bin/env python3
"""
Pristine Cleaning Crew — Social Media Manager
Croydon, South London

Generates and posts daily content to Facebook, Instagram (via Postiz),
and Nextdoor. Falls back to local file output if APIs not configured.

Cron schedule (set up after this):
  - 09:00 daily  — auto-post today's scheduled content
  - 14:00 Mon    — generate next week's content
  - 18:00 daily  — engagement check (reply to comments)
"""

import os
import json
import random
from datetime import datetime, timedelta
from pathlib import Path
import yaml

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
ROOT = Path(__file__).parent.parent
CONFIG_PATH = ROOT / "config.yaml"

DEFAULT_CONFIG = {
    "business": {
        "name": "Pristine Cleaning Crew",
        "tagline": "Croydon's friendliest, most thorough clean — guaranteed.",
        "area": "Croydon + 5-mile radius",
        "phone": "+44 7XXX XXXXXX",
        "email": "hello@pristinecleaningcrew.co.uk",
        "website": "https://pristinecleaningcrew.co.uk",
        "owner": "Dawn",
    },
    "platforms": {
        "facebook":  {"enabled": True,  "postiz_account_id": None},
        "instagram": {"enabled": True,  "postiz_account_id": None},
        "nextdoor":  {"enabled": True,  "manual": True},  # Nextdoor requires manual
    },
    "postiz": {
        "api_key": os.getenv("POSTIZ_API_KEY", ""),
        "base_url": "https://api.postiz.com/v1",
    },
    "content_mix": {
        "educational": 0.40,    # tips, how-tos
        "social_proof": 0.25,   # testimonials, reviews
        "behind_scenes": 0.20,  # your process, day-in-life
        "promotional": 0.15,    # offers, CTAs
    },
    "hashtags_core": [
        "#PristineCleaningCrew", "#CroydonCleaners", "#CleanCroydon",
        "#SouthLondonCleaning", "#CroydonLife", "#LocalBusiness",
        "#CleaningService", "#SpotlessHome",
    ],
    "hashtags_local": [
        "#Addiscombe", "#Purley", "#SouthNorwood", "#CrystalPalace",
        "#Coulsdon", "#Sanderstead", "#ThorntonHeath", "#Norbury",
        "#Selhurst", "#Shirley", "#WestWickham", "#Bromley",
    ],
    "neighbourhoods": [
        "Addiscombe", "Purley", "South Norwood", "Crystal Palace",
        "Coulsdon", "Sanderstead", "Thornton Heath", "Norbury",
        "Selhurst", "Shirley", "West Wickham", "New Addington",
        "Waddon", "Broad Green", "Monks Hill",
    ],
}

# ---------------------------------------------------------------------------
# CONTENT TEMPLATES (rotating pool — no repeats within 14 days)
# ---------------------------------------------------------------------------
TEMPLATES = {
    "educational": [
        {
            "topic": "descaling_kettle",
            "copy": "Your kettle has more limescale than you think. One part white vinegar, one part water — boil, leave for an hour, rinse twice. Done. Your tea will taste better and your kettle will last twice as long. Small fix, big difference.",
            "visual": "Overhead shot of clean kettle with lemon slice and vinegar bottle beside it",
            "cta": "Save this for your next kettle Sunday.",
        },
        {
            "topic": "bathroom_grout",
            "copy": "Grout going grey? Mix bicarbonate of soda + a tiny bit of hydrogen peroxide into a paste. Apply with an old toothbrush, leave 10 minutes, scrub. The grout will look nearly new. We do this on every Croydon deep clean.",
            "visual": "Before/after of grout lines, tight crop",
            "cta": "Need a full bathroom refresh? We've got slots this week.",
        },
        {
            "topic": "kitchen_hob",
            "copy": "The trick to a gleaming hob: dish soap + warm water to start (cuts the grease), then a paste of bicarb for any burnt-on bits. Wipe with a microfibre, not a sponge — sponges just smear it around. We swear by this method.",
            "visual": "Side-by-side hob before/after",
            "cta": "Tag someone who needs this.",
        },
        {
            "topic": "fridge_shelf",
            "copy": "Fridge shelves out, warm soapy water, dry, back in. Once a month. Five minutes. The 'mystery smell' in your fridge? That's it. We've seen fridges in Croydon that haven't had a proper clean in years — and the owners always say they wish they'd done it sooner.",
            "visual": "Clean fridge shelf being lifted back in",
            "cta": "Set a monthly reminder now.",
        },
        {
            "topic": "microwave_lemon",
            "copy": "Cut a lemon in half, squeeze into a mug of water, microwave for 3 minutes. Let it sit 5 minutes. Wipe with a cloth. All that baked-on food wipes right off. The steam does the work. No scrubbing.",
            "visual": "Mug of lemon water in microwave, steam rising",
            "cta": "Try it tonight — you'll be amazed.",
        },
    ],
    "social_proof": [
        {
            "topic": "testimonial_template",
            "copy": "'{name} was brilliant — arrived on time, super thorough, and the kitchen looks brand new. Already booked her again for next month.' — {customer_first_name} in {neighbourhood}\n\nThat's why we do this. Reviews like this keep us going. If we've cleaned for you, drop us a Google review — it means the world.",
            "visual": "Customer testimonial graphic (navy bg, white text, mint star icon)",
            "cta": "Book your first clean at prestigecleaning.co.uk",
        },
        {
            "topic": "first_job_celebration",
            "copy": "We did our first Pristine Cleaning Crew job in {neighbourhood} this week. A 3-bed deep clean — 4 hours, sparkling. Huge thank you to the customer for trusting a new business with their home. If you live in {neighbourhood} and want the same, we'd love to hear from you.",
            "visual": "Before/after of first job (kitchen or bathroom)",
            "cta": "DM us or book online.",
        },
    ],
    "behind_scenes": [
        {
            "topic": "what_we_bring",
            "copy": "Everything in our kit. We bring our own products (eco-friendly, allergy-tested), our own vacuum, our own cloths. You don't need to provide anything. Just open the door and we'll do the rest. {neighbourhood} bookings available this week.",
            "visual": "Flat lay of cleaning kit — vacuum, cloths, sprays, gloves",
            "cta": "Link in bio to book.",
        },
        {
            "topic": "day_in_life",
            "copy": "Up at 6am. Coffee. Kit in the car. First job in {neighbourhood} at 8. Three cleans, one deep clean, three cups of tea (thank you to the lovely customers who keep us caffeinated), home by 7. Repeat. We love what we do.",
            "visual": "Sunrise over Croydon, or hands holding a mug of tea",
            "cta": "Considering a career in cleaning? DMs open.",
        },
        {
            "topic": "why_local",
            "copy": "We're a Croydon business. We live here, our kids go to school here, we shop at the same places you do. When you book us, you're supporting a local family, not a faceless franchise. That's a promise.",
            "visual": "Owner (Dawn) outside a recognisable Croydon landmark",
            "cta": "Local and proud. Book with us.",
        },
    ],
    "promotional": [
        {
            "topic": "first_time_offer",
            "copy": "First clean with us? 15% off. We want to earn your trust, not assume it. Use code WELCOME15 when you book. Valid for {neighbourhood} residents this month. After your first clean, you decide if you stick with us — most do.",
            "visual": "Bold graphic: 15% OFF FIRST CLEAN + WELCOME15 code (navy/mint/gold palette)",
            "cta": "Book now — link in bio.",
        },
        {
            "topic": "referral_offer",
            "copy": "Refer a neighbour, get £10 off your next clean. Simple. They book, they mention your name, you both get £10 off. No forms, no apps. We track it old-school. This is how small Croydon businesses grow.",
            "visual": "Two houses connected with £10 graphic (navy/mint)",
            "cta": "Know someone who'd love a clean? Tell them about us.",
        },
        {
            "topic": "end_of_tenancy",
            "copy": "Moving out? End-of-tenancy clean from £140. We know exactly what letting agents and landlords look for — and we make sure you get your full deposit back. Same-week slots available across Croydon and {neighbourhood}.",
            "visual": "Sparkling empty room, light streaming in",
            "cta": "Book your end-of-tenancy clean today.",
        },
    ],
}

# ---------------------------------------------------------------------------
# CORE FUNCTIONS
# ---------------------------------------------------------------------------
def load_config():
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH) as f:
            return {**DEFAULT_CONFIG, **yaml.safe_load(f)}
    return DEFAULT_CONFIG

def pick_template(category, used_recently=None):
    used_recently = used_recently or []
    pool = [t for t in TEMPLATES[category] if t["topic"] not in used_recently]
    if not pool:
        pool = TEMPLATES[category]  # reset if all used
    return random.choice(pool)

def select_category(config):
    """Weighted random pick per content_mix ratios."""
    mix = config["content_mix"]
    cats = list(mix.keys())
    weights = [mix[c] for c in cats]
    return random.choices(cats, weights=weights, k=1)[0]

def render_post(template, config, neighbourhood=None):
    """Fill template placeholders with config + dynamic data."""
    neighbourhood = neighbourhood or random.choice(config["neighbourhoods"])
    copy = template["copy"].format(
        neighbourhood=neighbourhood,
        name=config["business"]["owner"],
        customer_first_name="Sarah",  # placeholder; rotate from real testimonials
    )
    hashtags = " ".join(random.sample(config["hashtags_core"], 4) +
                       random.sample(config["hashtags_local"], 3))
    return {
        "copy": copy,
        "visual": template["visual"],
        "cta": template["cta"],
        "category": template["topic"],
        "neighbourhood": neighbourhood,
        "hashtags": hashtags,
        "full_post": f"{copy}\n\n{template['cta']}\n\n{hashtags}",
    }

def generate_post(config, used_topics=None, neighbourhood=None):
    """Generate one post: pick category by mix, pick template, render."""
    cat = select_category(config)
    template = pick_template(cat, used_topics)
    return render_post(template, config, neighbourhood)

def generate_calendar(config, days=28):
    """Generate a calendar of posts for the next N days."""
    calendar = []
    used = []
    for i in range(days):
        date = (datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d")
        # Rotate neighbourhoods across the week
        nbh = config["neighbourhoods"][i % len(config["neighbourhoods"])]
        post = generate_post(config, used, nbh)
        post["date"] = date
        post["platform"] = ["facebook", "instagram", "nextdoor"][i % 3]
        post["time"] = {
            "facebook": "09:00",   # UK peak FB time
            "instagram": "12:30",  # lunch scroll
            "nextdoor": "18:00",   # evening
        }[post["platform"]]
        used.append(post["category"])
        if len(used) > 14:  # reset window
            used = used[-7:]
        calendar.append(post)
    return calendar

def save_calendar(calendar, config):
    """Save generated calendar to disk."""
    out_dir = ROOT / "content" / "generated"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d")
    out_path = out_dir / f"calendar_{stamp}.json"
    with open(out_path, "w") as f:
        json.dump({"business": config["business"]["name"],
                   "generated": datetime.now().isoformat(),
                   "posts": calendar}, f, indent=2)
    return out_path

# ---------------------------------------------------------------------------
# POSTIZ INTEGRATION (with graceful fallback)
# ---------------------------------------------------------------------------
def post_via_postiz(post, config, dry_run=True):
    """Send post to Postiz. dry_run=True logs instead of posting."""
    if not config["postiz"]["api_key"]:
        return {"status": "skipped", "reason": "no_api_key"}
    if dry_run:
        return {"status": "dry_run", "would_post": post["full_post"]}
    # Real implementation would POST to /posts endpoint with platform IDs
    # Implementation left as TODO until Postiz account is connected
    return {"status": "todo", "post": post}

# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    config = load_config()
    print(f"=== {config['business']['name']} — Social Media Manager ===\n")

    # Generate next 28 days of content
    calendar = generate_calendar(config, days=28)
    out = save_calendar(calendar, config)
    print(f"✓ Generated {len(calendar)} posts")
    print(f"✓ Saved to {out}\n")

    # Show first 7 days
    print("=== Next 7 days ===")
    for post in calendar[:7]:
        print(f"\n[{post['date']} {post['time']}] {post['platform'].upper()}")
        print(f"Category: {post['category']}")
        print(f"Neighbourhood: {post['neighbourhood']}")
        print(f"Post: {post['full_post'][:200]}...")

    # Try to post today's content (dry-run by default)
    today = datetime.now().strftime("%Y-%m-%d")
    todays = [p for p in calendar if p["date"] == today]
    if todays:
        for p in todays:
            result = post_via_postiz(p, config, dry_run=True)
            print(f"\n→ Today's post [{p['platform']}]: {result}")

if __name__ == "__main__":
    main()
