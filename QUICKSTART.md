# Quick Start Guide - 5 Minutes to Running

## Windows Users

### Step 1: Prerequisites (2 minutes)

1. **Install Python 3.8+** if not installed:
   - Download from [python.org](https://www.python.org/downloads/)
   - ✅ Check "Add Python to PATH" during installation

2. **Install Git** if not installed:
   - Download from [git-scm.com](https://git-scm.com/download/win)

### Step 2: Clone and Setup (2 minutes)

```batch
REM Open Command Prompt or PowerShell

REM Clone repository
git clone https://github.com/markbaxman/seo_optimizer_cloud.git
cd seo_optimizer_cloud

REM Run automated setup
setup.bat

REM Or manually:
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: Configure (1 minute)

```batch
REM Copy example config
copy .env.example .env

REM Edit with Notepad
notepad .env
```

Add your credentials:
```env
WORDPRESS_URL=https://budgiehub.com
WORDPRESS_USERNAME=your_username
WORDPRESS_APP_PASSWORD=xxxx xxxx xxxx xxxx xxxx xxxx
ANTHROPIC_API_KEY=sk-ant-...
UNSPLASH_ACCESS_KEY=...
```

### Step 4: Test and Run

```batch
REM Test configuration
python main.py --validate-config

REM Run initial audit
python main.py --audit

REM Run full optimization
python main.py --full
```

## Linux/Mac Users

```bash
# Clone
git clone https://github.com/markbaxman/seo_optimizer_cloud.git
cd seo_optimizer_cloud

# Setup
./setup.sh

# Configure
cp .env.example .env
nano .env  # Add your credentials

# Test
python main.py --validate-config

# Run
python main.py --audit
```

## Getting API Keys

### WordPress Application Password
1. WordPress Admin → Users → Profile
2. Scroll to "Application Passwords"
3. Name: "AdSense Agent"
4. Click "Add New"
5. Copy password (spaces are okay)

### Claude API Key
1. Go to [console.anthropic.com](https://console.anthropic.com/)
2. API Keys → Create Key
3. Copy key

### Unsplash API Key
1. Go to [unsplash.com/developers](https://unsplash.com/developers)
2. Register application
3. Copy Access Key

## Common Commands

```batch
REM Windows - activate venv first!
venv\Scripts\activate

REM Then run commands:
python main.py --audit              # Site audit only
python main.py --fix-pages          # Create missing pages
python main.py --content --articles 5  # Create 5 articles
python main.py --full               # Complete optimization
python main.py --quick-update       # Weekly update
python main.py --full --dry-run     # Test mode
```

## Troubleshooting

### "Python not found"
- Reinstall Python with "Add to PATH" checked
- Or add manually: System Properties → Environment Variables

### "No module named 'anthropic'"
```batch
venv\Scripts\activate
pip install -r requirements.txt
```

### "Can't connect to WordPress"
- Check URL (include https://)
- Verify Application Password (not regular password)
- Test in browser: https://yoursite.com/wp-json/wp/v2/posts

## Next Steps

1. ✅ Run `--audit` to see current site status
2. ✅ Run `--fix-pages` to create required pages
3. ✅ Run `--content --articles 3` to test content creation
4. ✅ Review generated content (saved as drafts)
5. ✅ Set up automation (see README.md)

For full documentation, see README.md
