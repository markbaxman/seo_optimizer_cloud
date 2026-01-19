# Quick Start Guide

Get your WordPress AdSense Optimization Agent running in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- WordPress site with REST API enabled
- WordPress Application Password
- Claude API key
- Unsplash API key

## Installation Steps

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt

# Download NLTK data
python -c "import nltk; nltk.download('punkt')"
```

### 2. Configure Credentials

```bash
# Copy example config
cp .env.example .env

# Edit .env with your credentials
nano .env  # or use your favorite editor
```

**Required settings:**
- `WORDPRESS_URL`: Your WordPress site URL (e.g., https://budgiehub.com)
- `WORDPRESS_USERNAME`: Your WordPress username
- `WORDPRESS_APP_PASSWORD`: Generated from WordPress (Users → Profile → Application Passwords)
- `ANTHROPIC_API_KEY`: From https://console.anthropic.com/
- `UNSPLASH_ACCESS_KEY`: From https://unsplash.com/developers

### 3. Test Configuration

```bash
python main.py --validate-config
```

You should see: "✓ Connected to WordPress as: YourName"

### 4. Run Initial Audit

```bash
python main.py --audit
```

This generates a report showing your site's AdSense readiness score.

### 5. Fix Critical Issues

```bash
python main.py --fix-pages
```

Creates missing essential pages (About, Contact, Privacy Policy, etc.)

### 6. Create Initial Content

```bash
python main.py --content --articles 3
```

Generates 3 new high-quality articles (saved as drafts for review).

## What's Next?

### Review Generated Content

1. Log in to your WordPress admin
2. Go to **Posts** → **All Posts**
3. Review the draft posts
4. Publish approved content

### Set Up Automation

**Option A: Built-in Scheduler**
```bash
python scheduler.py
```
Runs in the foreground. Press Ctrl+C to stop.

**Option B: Cron Job (Linux/Mac)**
```bash
crontab -e
# Add this line:
0 9 * * 1 cd /path/to/seo_optimizer_cloud && /path/to/venv/bin/python main.py --quick-update
```

**Option C: Run Manually Weekly**
```bash
python main.py --quick-update
```

## Common Commands

```bash
# Full optimization (all phases)
python main.py --full

# Audit only (no changes)
python main.py --audit

# Create new content
python main.py --content --articles 5

# Quick weekly update
python main.py --quick-update

# Test without making changes
python main.py --full --dry-run
```

## View Reports

Open HTML reports in your browser:

```bash
# On Linux/Mac
open reports/audit_report_*.html

# On Windows
start reports\audit_report_*.html
```

## Troubleshooting

**Can't connect to WordPress?**
- Check your WordPress URL includes https://
- Verify application password has no spaces
- Ensure WordPress REST API is enabled

**API errors?**
- Check API keys are valid
- Verify you have sufficient API quota
- Check internet connection

**NLTK errors?**
- Run: `python -c "import nltk; nltk.download('punkt')"`

## Getting Help

1. Check `logs/` directory for detailed error messages
2. Review the full README.md for comprehensive documentation
3. Ensure all API credentials are correct

## Success Metrics

After running the agent, you should see:
- ✅ AdSense readiness score improving (target: 80+)
- ✅ All required pages created
- ✅ Posts meeting 1500+ word minimum
- ✅ Regular content updates
- ✅ Proper SEO optimization

## Important Notes

- **Review AI Content**: Always review generated content before publishing
- **Gradual Growth**: Start with 1-2 articles per week
- **Monitor Reports**: Check HTML reports regularly
- **Backup First**: Backup your WordPress site before running
- **API Costs**: Be aware of Claude API usage costs

Good luck with your AdSense journey! 🚀
