# Pristine Cleaning Crew — Social Media & Growth System

> Croydon-based cleaning business. Just landed first customer. This system takes you from 1 customer to a full pipeline of 5-10+ recurring clients in 90 days.

## 🎯 What's in this folder

| Folder | What's there | When to use |
|---|---|---|
| **`brand/`** | Brand kit (name, colours, voice, logo brief) | Day 0 — before you post anything publicly |
| **`customers/FIRST_CUSTOMER_PLAYBOOK.md`** | The complete guide to winning customer #1 and turning them into 5 | **READ FIRST** — this is your week-1 playbook |
| **`customers/review_automation.py`** | Auto-sends Google review requests 24hrs after each job | Set up after you complete your first job |
| **`social/social_manager.py`** | Generates 28 days of content for FB/IG/Nextdoor | Run weekly to refill the content pipeline |
| **`content/`** | Generated social media posts (JSON) | Auto-populated by social_manager.py |
| **`seo/`** | Local SEO strategy (keywords, citations, GBP) | When subagent research completes |
| **`config.yaml`** | Master config — edit this to change business details, hashtags, neighbourhoods | First thing to customise |
| **`setup.sh`** | One-shot installer | Run once when you clone the repo |

## 🚀 Quick start (do this TODAY)

```bash
# 1. Run setup
cd ~/Developer/prestige-cleaning
./setup.sh

# 2. Edit config.yaml with your real details
nano config.yaml   # or: open -e config.yaml

# 3. Generate your first 28 days of content
./venv/bin/python3 social/social_manager.py

# 4. Read the first-customer playbook (your most important doc today)
open customers/FIRST_CUSTOMER_PLAYBOOK.md
```

## 📋 Day-by-day first-30-days checklist

### Day 0 (today)
- [ ] Read `customers/FIRST_CUSTOMER_PLAYBOOK.md`
- [ ] Edit `config.yaml` with your details
- [ ] Set up Gmail for the business (hello@prestigecleaning.co.uk or use your own)
- [ ] Register domain (prestigecleaning.co.uk, ~£10/yr)
- [ ] Set up Google Business Profile at business.google.com
- [ ] Get a logo made (Fiverr, £30-50)

### Day 1 (the clean itself)
- [ ] Follow the playbook walkthrough
- [ ] Take before/after photos (with permission)
- [ ] Hand-write thank-you note
- [ ] Ask for Google review in person
- [ ] Hand 2 business cards
- [ ] Mention referral offer

### Days 2-7
- [ ] Follow-up text (hour 2)
- [ ] Onboarding email if one-off (day 2)
- [ ] Review nudge if no review yet (day 3)
- [ ] Post first social media content (use generated calendar)
- [ ] Letterbox drop 50-100 flyers in customer's street
- [ ] Post in 3-5 local Facebook groups (Croydon, Purley, etc.)

### Days 8-30
- [ ] Letterbox drop round 2 (different streets)
- [ ] First Nextdoor post
- [ ] Ask customer 1 for referral
- [ ] Continue daily social posting
- [ ] Aim for 3-5 new customers by day 30

## 🤖 Automation

Once you have everything set up, run these on cron to keep the system humming:

```bash
# Add to crontab (crontab -e)
# Generate next 2 weeks of content, every Monday
0 8 * * 1 cd /Users/senator/Developer/prestige-cleaning && ./venv/bin/python3 social/social_manager.py >> logs/social.log 2>&1

# Process review requests + follow-ups, daily
0 10 * * * cd /Users/senator/Developer/prestige-cleaning && ./venv/bin/python3 customers/review_automation.py >> logs/reviews.log 2>&1
```

## 💡 Key principles

1. **Reviews > Ads.** A 5-star Google review beats any paid ad.
2. **Word of mouth > Social media.** The first 10 customers come from your network and letterbox drops, not Instagram.
3. **Consistency > Perfection.** One post a day, every day, beats one perfect post a month.
4. **Local > National.** "Croydon cleaners" beats "UK cleaning services" for SEO.
5. **Photos > Graphics.** Before/after of real jobs is your most powerful marketing.

## 📞 When you need help

- First 7 days: read FIRST_CUSTOMER_PLAYBOOK.md
- Social content: edit templates in social_manager.py
- SEO: see seo/SEO_STRATEGY.md (when delivered)
- Anything else: ask Optimus
