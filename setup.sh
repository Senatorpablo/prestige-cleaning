#!/bin/bash
# Prestige Cleaning Co. — One-shot setup
# Run this once after cloning the repo.

set -e

echo "=== Prestige Cleaning Co. — Setup ==="
echo ""

# 1. Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Install from https://python.org"
    exit 1
fi
echo "✓ Python 3 found: $(python3 --version)"

# 2. Create venv
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi
echo "✓ Virtual environment ready"

# 3. Install deps
echo "Installing dependencies..."
./venv/bin/pip install --quiet pyyaml requests 2>&1 | tail -1
echo "✓ Dependencies installed"

# 4. Create directories
mkdir -p content/generated logs customers/data
echo "✓ Directory structure ready"

# 5. First run of social manager (generates 28 days of content)
echo ""
echo "Generating your first 28 days of social content..."
./venv/bin/python3 social/social_manager.py > logs/first_run.log 2>&1
echo "✓ Content generated (see content/generated/)"

# 6. Optional: register cron jobs
echo ""
echo "=== Cron setup (optional) ==="
echo "To automate daily posting, add these to your crontab:"
echo ""
cat <<'EOF'
# Prestige Cleaning — generate new content
0 8 * * 1 cd /Users/senator/Developer/prestige-cleaning && ./venv/bin/python3 social/social_manager.py >> logs/social.log 2>&1

# Prestige Cleaning — process review requests
0 10 * * * cd /Users/senator/Developer/prestige-cleaning && ./venv/bin/python3 customers/review_automation.py >> logs/reviews.log 2>&1
EOF
echo ""
echo "Copy the above to your crontab: crontab -e"

# 7. Print next steps
echo ""
echo "=== Next steps ==="
echo "1. ✏️  Edit config.yaml — put your real phone, email, website"
echo "2. 🎨 Get a logo made (Fiverr £30-50, 24-48hr turnaround)"
echo "3. 📍 Set up Google Business Profile at business.google.com"
echo "4. 📝 Read customers/FIRST_CUSTOMER_PLAYBOOK.md"
echo "5. 📅 Read content/CONTENT_CALENDAR.md (when subagent delivers)"
echo "6. 🔍 Read seo/SEO_STRATEGY.md (when subagent delivers)"
echo ""
echo "=== Setup complete ==="
echo "Run ./venv/bin/python3 social/social_manager.py anytime to regenerate content."
