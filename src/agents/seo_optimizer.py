"""SEO Optimizer and Internal Linking Module"""

from typing import List, Dict, Any, Tuple
from bs4 import BeautifulSoup
import re
from ..wordpress_client import WordPressClient
from ..utils.helpers import (
    extract_headings, count_words, create_internal_link_html,
    clean_html
)

class SEOOptimizer:
    """Optimizes content for SEO and manages internal linking"""

    def __init__(self, wp_client: WordPressClient):
        self.wp_client = wp_client
        self.all_posts = []
        self.keyword_map = {}

    def initialize(self):
        """Initialize by loading all posts and building keyword map"""
        self.all_posts = self.wp_client.get_posts(per_page=100)
        self._build_keyword_map()

    def _build_keyword_map(self):
        """Build a map of keywords to posts for internal linking"""
        for post in self.all_posts:
            title = post['title']['rendered'].lower()
            content = clean_html(post['content']['rendered']).lower()

            # Extract keywords from title
            keywords = self._extract_keywords_from_text(title)

            # Add post to keyword map
            for keyword in keywords:
                if keyword not in self.keyword_map:
                    self.keyword_map[keyword] = []

                self.keyword_map[keyword].append({
                    'id': post['id'],
                    'title': post['title']['rendered'],
                    'url': post['link'],
                    'slug': post['slug']
                })

    def _extract_keywords_from_text(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Remove common words
        stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
            'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
            'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it',
            'we', 'they', 'what', 'which', 'who', 'when', 'where', 'why', 'how'
        }

        # Split and clean
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = []

        # Single words
        for word in words:
            if len(word) > 3 and word not in stopwords:
                keywords.append(word)

        # Two-word phrases
        for i in range(len(words) - 1):
            if words[i] not in stopwords or words[i + 1] not in stopwords:
                phrase = f"{words[i]} {words[i + 1]}"
                if len(phrase) > 6:
                    keywords.append(phrase)

        # Three-word phrases
        for i in range(len(words) - 2):
            phrase = f"{words[i]} {words[i + 1]} {words[i + 2]}"
            if len(phrase) > 10:
                keywords.append(phrase)

        return keywords

    def add_internal_links(self, content: str, current_post_id: int,
                          target_links: int = 3) -> Tuple[str, List[Dict[str, Any]]]:
        """Add internal links to content"""

        soup = BeautifulSoup(content, 'html.parser')
        paragraphs = soup.find_all('p')

        if not paragraphs:
            return content, []

        added_links = []
        links_added = 0

        # Find opportunities for internal links
        for paragraph in paragraphs:
            if links_added >= target_links:
                break

            text = paragraph.get_text()
            text_lower = text.lower()

            # Try to find matching keywords
            best_match = None
            best_keyword = None
            best_position = -1

            for keyword, posts in self.keyword_map.items():
                # Skip if keyword too short
                if len(keyword) < 4:
                    continue

                # Check if keyword appears in paragraph
                position = text_lower.find(keyword)
                if position != -1:
                    # Filter out current post
                    valid_posts = [p for p in posts if p['id'] != current_post_id]

                    if valid_posts:
                        # Prefer longer keywords (more specific)
                        if not best_match or len(keyword) > len(best_keyword):
                            best_match = valid_posts[0]
                            best_keyword = keyword
                            best_position = position

            # Add link if we found a match
            if best_match and best_keyword:
                # Find the exact match in the original text (preserve case)
                match = re.search(re.escape(best_keyword), text, re.IGNORECASE)
                if match:
                    original_text = match.group(0)

                    # Create link
                    link_tag = soup.new_tag('a',
                                           href=best_match['url'],
                                           title=best_match['title'])
                    link_tag.string = original_text

                    # Replace text with link in paragraph
                    paragraph_html = str(paragraph)
                    # Only replace first occurrence
                    new_html = paragraph_html.replace(original_text, str(link_tag), 1)

                    new_paragraph = BeautifulSoup(new_html, 'html.parser').p
                    paragraph.replace_with(new_paragraph)

                    added_links.append({
                        'keyword': best_keyword,
                        'target_post': best_match['title'],
                        'target_url': best_match['url']
                    })

                    links_added += 1

        return str(soup), added_links

    def optimize_headings(self, content: str, main_keyword: str) -> str:
        """Optimize headings for SEO"""
        soup = BeautifulSoup(content, 'html.parser')

        headings = soup.find_all(['h1', 'h2', 'h3', 'h4'])

        # Ensure H1 is present and contains keyword
        h1 = soup.find('h1')
        if not h1 and headings:
            # Convert first heading to H1
            headings[0].name = 'h1'

        # Check if main keyword appears in headings
        keyword_in_headings = False
        for heading in soup.find_all('h2'):
            if main_keyword.lower() in heading.get_text().lower():
                keyword_in_headings = True
                break

        # If keyword not in any H2, try to add it to the first H2
        if not keyword_in_headings:
            first_h2 = soup.find('h2')
            if first_h2:
                current_text = first_h2.get_text()
                # Only modify if it makes sense
                if 'introduction' in current_text.lower() or 'overview' in current_text.lower():
                    first_h2.string = f"{main_keyword}: {current_text}"

        return str(soup)

    def optimize_images(self, content: str, main_keyword: str) -> str:
        """Optimize image alt tags and titles"""
        soup = BeautifulSoup(content, 'html.parser')

        images = soup.find_all('img')

        for i, img in enumerate(images):
            # Ensure alt text exists
            if not img.get('alt') or img.get('alt') == '':
                img['alt'] = f"{main_keyword} - Image {i + 1}"

            # Ensure title exists
            if not img.get('title'):
                img['title'] = img.get('alt', f"{main_keyword}")

            # Add loading="lazy" for performance
            if not img.get('loading'):
                img['loading'] = 'lazy'

        return str(soup)

    def add_schema_markup(self, post: Dict[str, Any]) -> Dict[str, str]:
        """Generate schema markup for article"""
        title = post['title']['rendered']
        content = clean_html(post['content']['rendered'])
        excerpt = content[:200] + "..." if len(content) > 200 else content

        schema = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": title,
            "description": excerpt,
            "author": {
                "@type": "Person",
                "name": "BudgieHub Team"
            },
            "publisher": {
                "@type": "Organization",
                "name": "BudgieHub"
            },
            "datePublished": post.get('date', ''),
            "dateModified": post.get('modified', '')
        }

        return schema

    def optimize_post_for_seo(self, post: Dict[str, Any],
                              main_keyword: str = None) -> Dict[str, Any]:
        """Apply all SEO optimizations to a post"""

        content = post['content']['rendered']
        title = post['title']['rendered']

        # Extract main keyword if not provided
        if not main_keyword:
            main_keyword = self._extract_main_keyword(title)

        # Optimize headings
        content = self.optimize_headings(content, main_keyword)

        # Optimize images
        content = self.optimize_images(content, main_keyword)

        # Add internal links
        content, internal_links = self.add_internal_links(content, post['id'])

        # Generate SEO title (if needed)
        seo_title = self._generate_seo_title(title, main_keyword)

        # Generate meta description
        meta_description = self._generate_meta_description(content, main_keyword)

        return {
            'content': content,
            'title': seo_title,
            'meta_description': meta_description,
            'internal_links_added': len(internal_links),
            'internal_links': internal_links,
            'main_keyword': main_keyword
        }

    def update_internal_links_across_site(self, new_post: Dict[str, Any]) -> int:
        """Update internal links across all posts to include new post"""

        new_post_title = new_post['title']['rendered']
        new_post_url = new_post['link']
        new_post_keywords = self._extract_keywords_from_text(new_post_title.lower())

        updates_made = 0

        # Find posts that could link to this new post
        for post in self.all_posts[:20]:  # Limit to prevent too many updates
            if post['id'] == new_post['id']:
                continue

            content = post['content']['rendered']
            content_lower = clean_html(content).lower()

            # Check if any keywords from new post appear in this post
            found_keyword = None
            for keyword in new_post_keywords:
                if len(keyword) > 4 and keyword in content_lower:
                    found_keyword = keyword
                    break

            if found_keyword:
                # Try to add link
                updated_content, links = self.add_internal_links(
                    content,
                    post['id'],
                    target_links=1
                )

                if links and updated_content != content:
                    try:
                        self.wp_client.update_post(
                            post['id'],
                            content=updated_content
                        )
                        updates_made += 1
                    except Exception as e:
                        print(f"Warning: Failed to update post {post['id']}: {str(e)}")

        return updates_made

    def _extract_main_keyword(self, title: str) -> str:
        """Extract main keyword from title"""
        # Remove common words and take the most important phrase
        clean_title = title.lower()
        clean_title = re.sub(r'\b(how|to|the|a|an|for|your|budgie|budgerigar)\b', '', clean_title)
        clean_title = clean_title.strip()

        # Take first 2-3 words as main keyword
        words = clean_title.split()[:3]
        return ' '.join(words) if words else title.lower()

    def _generate_seo_title(self, title: str, keyword: str) -> str:
        """Generate SEO-optimized title"""
        # If title already good, return as is
        if len(title) <= 60 and keyword.lower() in title.lower():
            return title

        # If too long, shorten
        if len(title) > 60:
            # Try to keep keyword
            if keyword.lower() in title.lower():
                return title[:57] + "..."
            else:
                return f"{keyword.title()}: {title[:45]}..."

        return title

    def _generate_meta_description(self, content: str, keyword: str) -> str:
        """Generate meta description"""
        clean_content = clean_html(content)

        # Try to find sentence containing keyword
        sentences = re.split(r'[.!?]+', clean_content)

        description = ""
        for sentence in sentences[:5]:
            if keyword.lower() in sentence.lower() and len(sentence) > 50:
                description = sentence.strip()
                break

        # If no good sentence found, use first sentence
        if not description and sentences:
            description = sentences[0].strip()

        # Trim to 155 characters
        if len(description) > 155:
            description = description[:152] + "..."

        return description

    def audit_post_seo(self, post: Dict[str, Any]) -> Dict[str, Any]:
        """Audit a post's SEO and provide recommendations"""

        content = post['content']['rendered']
        title = post['title']['rendered']

        audit = {
            'post_id': post['id'],
            'title': title,
            'score': 100,
            'issues': [],
            'recommendations': []
        }

        # Check title length
        if len(title) > 60:
            audit['issues'].append("Title is too long (over 60 characters)")
            audit['score'] -= 10

        # Check content length
        word_count = count_words(content)
        if word_count < 1500:
            audit['issues'].append(f"Content is too short ({word_count} words)")
            audit['score'] -= 20

        # Check headings
        headings = extract_headings(content)
        if len(headings) < 3:
            audit['issues'].append("Not enough headings for good structure")
            audit['score'] -= 10

        # Check internal links
        soup = BeautifulSoup(content, 'html.parser')
        internal_links = len([a for a in soup.find_all('a') if not a.get('href', '').startswith('http')])

        if internal_links == 0:
            audit['issues'].append("No internal links found")
            audit['score'] -= 15

        # Check images
        images = soup.find_all('img')
        if len(images) < 3:
            audit['issues'].append(f"Only {len(images)} images (recommend at least 3)")
            audit['score'] -= 10

        # Check image alt tags
        missing_alt = [img for img in images if not img.get('alt')]
        if missing_alt:
            audit['issues'].append(f"{len(missing_alt)} images missing alt text")
            audit['score'] -= 5

        # Recommendations
        if audit['score'] < 80:
            audit['recommendations'].append("Consider rewriting or expanding this post")
        if internal_links < 3:
            audit['recommendations'].append("Add more internal links to related content")
        if len(images) < 3:
            audit['recommendations'].append("Add more relevant images")

        return audit
