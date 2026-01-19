"""Configuration management for the WordPress AdSense Agent"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the WordPress AdSense Agent"""

    # WordPress Configuration
    WORDPRESS_URL = os.getenv('WORDPRESS_URL', '')
    WORDPRESS_USERNAME = os.getenv('WORDPRESS_USERNAME', '')
    WORDPRESS_APP_PASSWORD = os.getenv('WORDPRESS_APP_PASSWORD', '')

    # Claude API Configuration
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')

    # Unsplash API Configuration
    UNSPLASH_ACCESS_KEY = os.getenv('UNSPLASH_ACCESS_KEY', '')

    # Agent Configuration
    SITE_NAME = os.getenv('SITE_NAME', 'BudgieHub')
    SITE_NICHE = os.getenv('SITE_NICHE', 'budgie care, budgerigar pets, parakeet care')
    MIN_CONTENT_LENGTH = int(os.getenv('MIN_CONTENT_LENGTH', '1500'))
    TARGET_CONTENT_LENGTH = int(os.getenv('TARGET_CONTENT_LENGTH', '2000'))
    WEEKLY_NEW_ARTICLES = int(os.getenv('WEEKLY_NEW_ARTICLES', '1'))
    DRY_RUN = os.getenv('DRY_RUN', 'false').lower() == 'true'

    # Email Configuration
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USER = os.getenv('SMTP_USER', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    NOTIFICATION_EMAIL = os.getenv('NOTIFICATION_EMAIL', '')

    # Paths
    BASE_DIR = Path(__file__).parent.parent
    LOGS_DIR = BASE_DIR / 'logs'
    REPORTS_DIR = BASE_DIR / 'reports'
    TEMPLATES_DIR = BASE_DIR / 'src' / 'templates'

    # Content Rules for AdSense Compliance
    FORBIDDEN_TOPICS = [
        'adult content', 'violence', 'hate speech', 'gambling',
        'weapons', 'illegal activity', 'drugs', 'alcohol abuse'
    ]

    REQUIRED_PAGES = [
        'About Us',
        'Contact',
        'Privacy Policy',
        'Terms of Service',
        'Disclaimer'
    ]

    # SEO Configuration
    MIN_IMAGES_PER_POST = 3
    MAX_IMAGES_PER_POST = 5
    TARGET_INTERNAL_LINKS = 3

    @classmethod
    def validate(cls):
        """Validate that all required configuration is present"""
        errors = []

        if not cls.WORDPRESS_URL:
            errors.append("WORDPRESS_URL is required")
        if not cls.WORDPRESS_USERNAME:
            errors.append("WORDPRESS_USERNAME is required")
        if not cls.WORDPRESS_APP_PASSWORD:
            errors.append("WORDPRESS_APP_PASSWORD is required")
        if not cls.ANTHROPIC_API_KEY:
            errors.append("ANTHROPIC_API_KEY is required")
        if not cls.UNSPLASH_ACCESS_KEY:
            errors.append("UNSPLASH_ACCESS_KEY is required")

        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")

        # Create necessary directories
        cls.LOGS_DIR.mkdir(exist_ok=True)
        cls.REPORTS_DIR.mkdir(exist_ok=True)

        return True

config = Config()
