# WordPress AdSense Optimization Agent for BudgieHub

An autonomous AI agent that optimizes your WordPress site for Google AdSense approval by analyzing content, fixing issues, creating quality articles, and maintaining ongoing optimization.

## 🚀 Features

### Phase 1: Audit & Analysis
- **Content Analysis**: Analyzes all posts for word count, SEO quality, readability, and images
- **Site Structure Check**: Verifies presence of required pages (About, Contact, Privacy Policy, etc.)
- **AdSense Compliance**: Checks content against AdSense policies
- **Readiness Score**: Provides an overall score (0-100) for AdSense readiness
- **Detailed Reports**: Generates beautiful HTML reports with actionable insights

### Phase 2: Fix Critical Issues
- **Auto-Create Essential Pages**: Generates About Us, Contact, Privacy Policy, Terms of Service, and Disclaimer pages
- **Navigation Improvements**: Provides recommendations for better site structure
- **AdSense Compliance**: Ensures all required legal pages are in place

### Phase 3: Content Creation & Improvement
- **AI-Powered Content Generation**: Creates 1500-2500 word articles using Claude API
- **Automated Image Integration**: Fetches relevant images from Unsplash with proper attribution
- **SEO Optimization**: Optimizes headings, images, and internal links
- **Content Gap Analysis**: Identifies missing topics and creates content to fill gaps
- **Post Improvement**: Rewrites weak posts to meet quality standards
- **Internal Linking**: Automatically adds relevant internal links across content

### Phase 4: Automation
- **Scheduled Runs**: Weekly content creation and monthly audits
- **Continuous Optimization**: Keeps your site improving over time
- **Activity Logging**: Tracks all changes and generates reports

## 📋 Requirements

- Python 3.8 or higher
- WordPress site with REST API enabled
- WordPress Application Password
- Claude API key (Anthropic)
- Unsplash API access key

## 🔧 Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd seo_optimizer_cloud
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download NLTK Data

```bash
python -c "import nltk; nltk.download('punkt')"
```

### 5. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
# WordPress Configuration
WORDPRESS_URL=https://yoursite.com
WORDPRESS_USERNAME=your_username
WORDPRESS_APP_PASSWORD=your_app_password

# Claude API Configuration
ANTHROPIC_API_KEY=your_anthropic_api_key

# Unsplash API Configuration
UNSPLASH_ACCESS_KEY=your_unsplash_access_key

# Agent Configuration
SITE_NAME=BudgieHub
SITE_NICHE=budgie care, budgerigar pets, parakeet care
MIN_CONTENT_LENGTH=1500
TARGET_CONTENT_LENGTH=2000
WEEKLY_NEW_ARTICLES=1
```

## 🔑 Getting API Credentials

### WordPress Application Password

1. Log in to your WordPress admin dashboard
2. Go to **Users** → **Profile**
3. Scroll down to **Application Passwords**
4. Enter a name (e.g., "AdSense Agent")
5. Click **Add New Application Password**
6. Copy the generated password (it will only show once!)

### Claude API Key

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to **API Keys**
4. Create a new API key
5. Copy the key

### Unsplash API Key

1. Go to [Unsplash Developers](https://unsplash.com/developers)
2. Create an account or log in
3. Create a new application
4. Copy your **Access Key**

## 🎯 Usage

### Validate Configuration

First, test your configuration and WordPress connection:

```bash
python main.py --validate-config
```

### Run Full Optimization (All Phases)

```bash
python main.py --full
```

This will:
1. Audit your entire site
2. Create missing essential pages
3. Generate new articles
4. Improve existing weak posts
5. Optimize SEO and internal linking

### Run Individual Phases

**Phase 1: Audit Only**
```bash
python main.py --audit
```

**Phase 2: Fix Critical Issues**
```bash
python main.py --fix-pages
```

**Phase 3: Content Creation**
```bash
python main.py --content --articles 5
```

**Quick Weekly Update**
```bash
python main.py --quick-update
```

### Dry Run Mode

Test the agent without making changes:

```bash
python main.py --full --dry-run
```

## 🤖 Automated Scheduling

### Option 1: Using the Built-in Scheduler

Run the scheduler script to enable automated weekly updates:

```bash
python scheduler.py
```

The scheduler will:
- Run weekly content updates every Monday at 9:00 AM
- Run monthly audits on the 1st of each month at 10:00 AM

### Option 2: Using Cron (Linux/Mac)

Edit your crontab:

```bash
crontab -e
```

Add this line for weekly runs every Monday at 9:00 AM:

```cron
0 9 * * 1 cd /path/to/seo_optimizer_cloud && /path/to/venv/bin/python main.py --quick-update
```

### Option 3: Using systemd Timer (Linux)

Create a systemd service file: `/etc/systemd/system/adsense-agent.service`

```ini
[Unit]
Description=WordPress AdSense Optimization Agent
After=network.target

[Service]
Type=oneshot
User=your_user
WorkingDirectory=/path/to/seo_optimizer_cloud
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/python main.py --quick-update

[Install]
WantedBy=multi-user.target
```

Create a timer file: `/etc/systemd/system/adsense-agent.timer`

```ini
[Unit]
Description=Run AdSense Agent Weekly

[Timer]
OnCalendar=Mon *-*-* 09:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

Enable and start:

```bash
sudo systemctl enable adsense-agent.timer
sudo systemctl start adsense-agent.timer
```

### Option 4: Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger to weekly (Monday, 9:00 AM)
4. Action: Start a program
5. Program: `C:\path\to\venv\Scripts\python.exe`
6. Arguments: `main.py --quick-update`
7. Start in: `C:\path\to\seo_optimizer_cloud`

## 📊 Reports and Logs

### Reports

HTML reports are saved in the `reports/` directory:
- **Audit Reports**: Comprehensive analysis with readiness score
- **Activity Reports**: Summary of agent actions (posts created/updated)

Open reports in your browser to view detailed, formatted results.

### Logs

Logs are saved in the `logs/` directory with timestamps:
- Console output is also saved to log files
- Each run creates a new log file
- Review logs for detailed execution information

## 🎨 Project Structure

```
seo_optimizer_cloud/
├── src/
│   ├── agents/
│   │   ├── content_analyzer.py    # Phase 1: Content analysis
│   │   ├── page_generator.py      # Phase 2: Essential pages
│   │   ├── content_generator.py   # Phase 3: AI content creation
│   │   ├── image_fetcher.py       # Unsplash integration
│   │   └── seo_optimizer.py       # SEO and internal linking
│   ├── utils/
│   │   ├── logger.py              # Logging system
│   │   ├── reporter.py            # HTML report generation
│   │   └── helpers.py             # Utility functions
│   ├── adsense_agent.py           # Main agent orchestrator
│   ├── wordpress_client.py        # WordPress REST API client
│   └── config.py                  # Configuration management
├── main.py                        # Main entry point
├── scheduler.py                   # Automated scheduling
├── requirements.txt               # Python dependencies
├── .env.example                   # Example environment file
├── .gitignore
└── README.md
```

## 🔒 AdSense Compliance

The agent ensures all content meets Google AdSense policies:

### ✅ What It Does
- Creates original, helpful content
- Ensures minimum content length (1500+ words)
- Adds proper disclaimers for health/medical topics
- Creates required legal pages (Privacy Policy, Terms, etc.)
- Uses family-friendly language
- Provides accurate, factual information
- Adds proper image attribution

### ❌ What It Avoids
- Adult content, violence, hate speech
- Gambling, weapons, illegal activities
- Clickbait or misleading headlines
- Plagiarized content
- Content that violates AdSense policies

## 🛠️ Troubleshooting

### Connection Issues

**Problem**: "Failed to connect to WordPress"

**Solution**:
1. Verify WordPress URL is correct (include https://)
2. Ensure WordPress REST API is enabled
3. Check application password is correct (no spaces)
4. Verify user has sufficient permissions

### API Rate Limits

**Problem**: "API rate limit exceeded"

**Solution**:
1. Add delays between requests (already implemented)
2. Reduce number of articles created per run
3. Check your API key quotas

### Missing Images

**Problem**: Images not appearing in posts

**Solution**:
1. Verify Unsplash API key is valid
2. Check WordPress media library permissions
3. Ensure site can download external images

### NLTK Data Missing

**Problem**: "Resource 'punkt' not found"

**Solution**:
```bash
python -c "import nltk; nltk.download('punkt')"
```

## 📈 Best Practices

1. **Start with an Audit**: Run `--audit` first to understand your site's current state
2. **Review Generated Content**: Generated posts are set to "draft" for your review
3. **Monitor Reports**: Check HTML reports regularly for insights
4. **Gradual Rollout**: Start with 1-2 articles per week, then increase
5. **Manual Review**: Always review AI-generated content before publishing
6. **Keep Credentials Secure**: Never commit .env file to version control
7. **Regular Audits**: Run monthly audits to track progress

## 🔄 Workflow Example

### Initial Setup (One-time)

```bash
# 1. Validate configuration
python main.py --validate-config

# 2. Run initial audit
python main.py --audit

# 3. Create missing pages
python main.py --fix-pages

# 4. Generate initial content batch
python main.py --content --articles 5
```

### Ongoing Maintenance (Automated)

```bash
# Run scheduler for automated weekly updates
python scheduler.py
```

Or use cron/systemd timer for scheduled runs.

## 📝 Configuration Options

Edit `.env` to customize behavior:

- `MIN_CONTENT_LENGTH`: Minimum words per post (default: 1500)
- `TARGET_CONTENT_LENGTH`: Target words for new posts (default: 2000)
- `WEEKLY_NEW_ARTICLES`: Articles created per weekly run (default: 1)
- `MIN_IMAGES_PER_POST`: Minimum images per post (default: 3)
- `DRY_RUN`: Set to "true" for testing without changes

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is provided as-is for personal use. Ensure compliance with:
- WordPress Terms of Service
- Google AdSense Program Policies
- Anthropic Terms of Service
- Unsplash API Guidelines

## ⚠️ Disclaimer

This tool is designed to help optimize WordPress sites for AdSense approval. However:

- **No Guarantee**: Using this tool does not guarantee AdSense approval
- **Review Content**: Always review AI-generated content before publishing
- **Compliance**: You are responsible for ensuring content meets AdSense policies
- **API Costs**: Be aware of API usage costs (Claude, Unsplash)
- **Backups**: Always backup your WordPress site before running automated tools

## 🆘 Support

For issues, questions, or suggestions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review log files in `logs/` directory
3. Open an issue on GitHub (if applicable)

## 🎉 Success Tips

To maximize your chances of AdSense approval:

1. **Quality Over Quantity**: Focus on helpful, original content
2. **Regular Updates**: Maintain a consistent posting schedule
3. **User Experience**: Ensure fast loading times and mobile-friendly design
4. **Traffic**: Build organic traffic before applying to AdSense
5. **Age**: Sites typically need 6+ months of history
6. **Content Variety**: Cover multiple aspects of your niche
7. **Engagement**: Encourage comments and social sharing

Good luck with your AdSense approval! 🚀
