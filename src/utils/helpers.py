"""Helper functions for the WordPress AdSense Agent"""

import re
from typing import List, Dict, Any
from datetime import datetime
import textstat
from bs4 import BeautifulSoup
from slugify import slugify

def clean_html(html_content: str) -> str:
    """Remove HTML tags and return clean text"""
    soup = BeautifulSoup(html_content, 'html.parser')
    return soup.get_text(strip=True)

def count_words(text: str) -> int:
    """Count words in text"""
    clean_text = clean_html(text) if '<' in text else text
    words = re.findall(r'\b\w+\b', clean_text)
    return len(words)

def calculate_readability(text: str) -> Dict[str, float]:
    """Calculate readability scores for text"""
    clean_text = clean_html(text) if '<' in text else text

    return {
        'flesch_reading_ease': textstat.flesch_reading_ease(clean_text),
        'flesch_kincaid_grade': textstat.flesch_kincaid_grade(clean_text),
        'smog_index': textstat.smog_index(clean_text),
        'automated_readability_index': textstat.automated_readability_index(clean_text),
    }

def extract_headings(html_content: str) -> List[Dict[str, str]]:
    """Extract all headings from HTML content"""
    soup = BeautifulSoup(html_content, 'html.parser')
    headings = []

    for tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
        for heading in soup.find_all(tag):
            headings.append({
                'level': tag,
                'text': heading.get_text(strip=True)
            })

    return headings

def extract_links(html_content: str) -> Dict[str, List[str]]:
    """Extract internal and external links from HTML content"""
    soup = BeautifulSoup(html_content, 'html.parser')
    links = {
        'internal': [],
        'external': []
    }

    for link in soup.find_all('a', href=True):
        href = link['href']
        if href.startswith('http'):
            links['external'].append(href)
        else:
            links['internal'].append(href)

    return links

def extract_images(html_content: str) -> List[Dict[str, str]]:
    """Extract all images from HTML content"""
    soup = BeautifulSoup(html_content, 'html.parser')
    images = []

    for img in soup.find_all('img'):
        images.append({
            'src': img.get('src', ''),
            'alt': img.get('alt', ''),
            'title': img.get('title', '')
        })

    return images

def generate_slug(title: str) -> str:
    """Generate URL-friendly slug from title"""
    return slugify(title)

def format_html_content(content: str, headings: List[str], paragraphs: List[str]) -> str:
    """Format content with proper HTML structure"""
    html_parts = []

    for i, (heading, paragraph) in enumerate(zip(headings, paragraphs)):
        html_parts.append(f"<h2>{heading}</h2>")
        html_parts.append(f"<p>{paragraph}</p>")

    return '\n\n'.join(html_parts)

def is_mobile_responsive(html_content: str) -> bool:
    """Check if HTML content has responsive elements"""
    soup = BeautifulSoup(html_content, 'html.parser')

    # Check for viewport meta tag
    viewport = soup.find('meta', attrs={'name': 'viewport'})
    if not viewport:
        return False

    # Check for responsive images
    images = soup.find_all('img')
    for img in images:
        if 'width' in img.attrs and 'px' in str(img.attrs['width']):
            return False

    return True

def sanitize_content(content: str, forbidden_topics: List[str]) -> bool:
    """Check if content contains forbidden topics for AdSense"""
    content_lower = content.lower()

    for topic in forbidden_topics:
        if topic.lower() in content_lower:
            return False

    return True

def calculate_keyword_density(text: str, keyword: str) -> float:
    """Calculate keyword density in text"""
    clean_text = clean_html(text).lower()
    keyword_lower = keyword.lower()

    total_words = count_words(clean_text)
    keyword_count = clean_text.count(keyword_lower)

    if total_words == 0:
        return 0.0

    return (keyword_count / total_words) * 100

def generate_report_filename(report_type: str) -> str:
    """Generate filename for report"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f"{report_type}_{timestamp}.html"

def create_internal_link_html(text: str, url: str, title: str = "") -> str:
    """Create HTML for an internal link"""
    if title:
        return f'<a href="{url}" title="{title}">{text}</a>'
    return f'<a href="{url}">{text}</a>'

def split_into_sentences(text: str) -> List[str]:
    """Split text into sentences"""
    clean_text = clean_html(text) if '<' in text else text
    sentences = re.split(r'[.!?]+', clean_text)
    return [s.strip() for s in sentences if s.strip()]

def check_sentence_complexity(text: str, max_words: int = 25) -> List[str]:
    """Find sentences that are too complex (too many words)"""
    sentences = split_into_sentences(text)
    complex_sentences = []

    for sentence in sentences:
        word_count = count_words(sentence)
        if word_count > max_words:
            complex_sentences.append(sentence)

    return complex_sentences
