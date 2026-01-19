"""Content Analyzer for Phase 1: Audit & Analysis"""

from typing import List, Dict, Any, Tuple
from datetime import datetime
from ..wordpress_client import WordPressClient
from ..utils.helpers import (
    count_words, calculate_readability, extract_headings,
    extract_links, extract_images, sanitize_content,
    check_sentence_complexity, clean_html
)
from ..config import config

class ContentAnalyzer:
    """Analyzes WordPress content for AdSense compliance"""

    def __init__(self, wp_client: WordPressClient):
        self.wp_client = wp_client
        self.issues = []
        self.recommendations = []

    def analyze_all(self) -> Dict[str, Any]:
        """Perform complete site analysis"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'site_url': config.WORDPRESS_URL,
            'posts_analysis': self.analyze_all_posts(),
            'pages_analysis': self.analyze_pages(),
            'site_structure': self.analyze_site_structure(),
            'issues': self.issues,
            'recommendations': self.recommendations,
            'adsense_readiness_score': 0
        }

        # Calculate AdSense readiness score
        report['adsense_readiness_score'] = self._calculate_readiness_score(report)

        return report

    def analyze_all_posts(self) -> Dict[str, Any]:
        """Analyze all published posts"""
        posts = self.wp_client.get_posts(per_page=100)

        analysis = {
            'total_posts': len(posts),
            'posts_under_min_length': [],
            'posts_with_poor_seo': [],
            'posts_with_readability_issues': [],
            'posts_missing_images': [],
            'posts_with_few_headings': [],
            'posts_with_no_internal_links': [],
            'healthy_posts': [],
            'average_word_count': 0,
            'average_readability': {}
        }

        total_words = 0
        readability_scores = {
            'flesch_reading_ease': [],
            'flesch_kincaid_grade': [],
            'smog_index': [],
            'automated_readability_index': []
        }

        for post in posts:
            post_analysis = self.analyze_single_post(post)

            # Track issues
            if post_analysis['word_count'] < config.MIN_CONTENT_LENGTH:
                analysis['posts_under_min_length'].append({
                    'id': post['id'],
                    'title': post['title']['rendered'],
                    'word_count': post_analysis['word_count'],
                    'url': post['link']
                })

            if post_analysis['headings_count'] < 3:
                analysis['posts_with_few_headings'].append({
                    'id': post['id'],
                    'title': post['title']['rendered'],
                    'headings_count': post_analysis['headings_count']
                })

            if post_analysis['images_count'] < config.MIN_IMAGES_PER_POST:
                analysis['posts_missing_images'].append({
                    'id': post['id'],
                    'title': post['title']['rendered'],
                    'images_count': post_analysis['images_count']
                })

            if post_analysis['internal_links_count'] == 0:
                analysis['posts_with_no_internal_links'].append({
                    'id': post['id'],
                    'title': post['title']['rendered']
                })

            if post_analysis['readability']['flesch_reading_ease'] < 50:
                analysis['posts_with_readability_issues'].append({
                    'id': post['id'],
                    'title': post['title']['rendered'],
                    'flesch_score': post_analysis['readability']['flesch_reading_ease']
                })

            # Track healthy posts
            if (post_analysis['word_count'] >= config.MIN_CONTENT_LENGTH and
                post_analysis['headings_count'] >= 3 and
                post_analysis['images_count'] >= config.MIN_IMAGES_PER_POST and
                post_analysis['internal_links_count'] > 0):
                analysis['healthy_posts'].append({
                    'id': post['id'],
                    'title': post['title']['rendered']
                })

            # Aggregate stats
            total_words += post_analysis['word_count']
            for key in readability_scores:
                readability_scores[key].append(post_analysis['readability'][key])

        # Calculate averages
        if posts:
            analysis['average_word_count'] = total_words // len(posts)
            analysis['average_readability'] = {
                key: sum(values) / len(values) if values else 0
                for key, values in readability_scores.items()
            }

        # Generate issues and recommendations
        self._generate_post_issues(analysis)

        return analysis

    def analyze_single_post(self, post: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a single post"""
        content = post['content']['rendered']
        title = post['title']['rendered']

        analysis = {
            'id': post['id'],
            'title': title,
            'word_count': count_words(content),
            'headings': extract_headings(content),
            'headings_count': len(extract_headings(content)),
            'links': extract_links(content),
            'internal_links_count': len(extract_links(content)['internal']),
            'external_links_count': len(extract_links(content)['external']),
            'images': extract_images(content),
            'images_count': len(extract_images(content)),
            'readability': calculate_readability(content),
            'complex_sentences': check_sentence_complexity(content),
            'adsense_compliant': sanitize_content(content, config.FORBIDDEN_TOPICS),
            'has_featured_image': post.get('featured_media', 0) > 0
        }

        return analysis

    def analyze_pages(self) -> Dict[str, Any]:
        """Analyze site pages for required AdSense pages"""
        pages = self.wp_client.get_pages()

        analysis = {
            'total_pages': len(pages),
            'existing_pages': [page['title']['rendered'] for page in pages],
            'missing_required_pages': [],
            'pages_list': []
        }

        # Check for required pages
        existing_titles_lower = [p.lower() for p in analysis['existing_pages']]

        for required_page in config.REQUIRED_PAGES:
            # Check if any existing page matches (case-insensitive)
            found = any(required_page.lower() in title for title in existing_titles_lower)

            if not found:
                analysis['missing_required_pages'].append(required_page)

        # Analyze each page
        for page in pages:
            page_analysis = {
                'id': page['id'],
                'title': page['title']['rendered'],
                'word_count': count_words(page['content']['rendered']),
                'url': page['link']
            }
            analysis['pages_list'].append(page_analysis)

        if analysis['missing_required_pages']:
            self.issues.append({
                'severity': 'critical',
                'category': 'required_pages',
                'message': f"Missing required pages for AdSense: {', '.join(analysis['missing_required_pages'])}"
            })

        return analysis

    def analyze_site_structure(self) -> Dict[str, Any]:
        """Analyze overall site structure"""
        categories = self.wp_client.get_categories()
        tags = self.wp_client.get_tags()

        analysis = {
            'total_categories': len(categories),
            'total_tags': len(tags),
            'categories': [{'name': cat['name'], 'count': cat['count']} for cat in categories],
            'tags': [{'name': tag['name'], 'count': tag['count']} for tag in tags],
            'has_navigation': True,  # Assume true if site exists
            'has_breadcrumbs': False  # Would need theme check
        }

        # Check category structure
        if len(categories) < 3:
            self.issues.append({
                'severity': 'medium',
                'category': 'site_structure',
                'message': 'Limited category structure. Consider adding more categories for better organization.'
            })

        # Check if categories are being used
        unused_categories = [cat for cat in categories if cat['count'] == 0]
        if unused_categories:
            self.recommendations.append({
                'category': 'site_structure',
                'message': f"You have {len(unused_categories)} unused categories. Consider removing them or adding content."
            })

        return analysis

    def _generate_post_issues(self, analysis: Dict[str, Any]):
        """Generate issues and recommendations from post analysis"""

        # Critical issues
        if len(analysis['posts_under_min_length']) > 0:
            self.issues.append({
                'severity': 'critical',
                'category': 'content_length',
                'message': f"{len(analysis['posts_under_min_length'])} posts are under {config.MIN_CONTENT_LENGTH} words. AdSense prefers substantial content.",
                'affected_posts': analysis['posts_under_min_length']
            })

        # Medium issues
        if len(analysis['posts_missing_images']) > 0:
            self.issues.append({
                'severity': 'medium',
                'category': 'images',
                'message': f"{len(analysis['posts_missing_images'])} posts have fewer than {config.MIN_IMAGES_PER_POST} images.",
                'affected_posts': analysis['posts_missing_images']
            })

        if len(analysis['posts_with_no_internal_links']) > 0:
            self.issues.append({
                'severity': 'medium',
                'category': 'internal_linking',
                'message': f"{len(analysis['posts_with_no_internal_links'])} posts have no internal links. Internal linking improves SEO and user engagement.",
                'affected_posts': analysis['posts_with_no_internal_links']
            })

        if len(analysis['posts_with_few_headings']) > 0:
            self.issues.append({
                'severity': 'medium',
                'category': 'seo',
                'message': f"{len(analysis['posts_with_few_headings'])} posts have fewer than 3 headings. Proper heading structure improves readability and SEO.",
                'affected_posts': analysis['posts_with_few_headings']
            })

        # Recommendations
        if analysis['average_word_count'] < config.TARGET_CONTENT_LENGTH:
            self.recommendations.append({
                'category': 'content_quality',
                'message': f"Average post length is {analysis['average_word_count']} words. Target {config.TARGET_CONTENT_LENGTH}+ words for better AdSense performance."
            })

        if len(analysis['healthy_posts']) > 0:
            self.recommendations.append({
                'category': 'content_quality',
                'message': f"Great job! {len(analysis['healthy_posts'])} posts meet quality standards. Use these as templates for improvement."
            })

    def _calculate_readiness_score(self, report: Dict[str, Any]) -> float:
        """Calculate overall AdSense readiness score (0-100)"""
        score = 100.0

        # Deduct for critical issues
        for issue in self.issues:
            if issue['severity'] == 'critical':
                score -= 15
            elif issue['severity'] == 'medium':
                score -= 5

        # Deduct for missing pages
        missing_pages = len(report['pages_analysis']['missing_required_pages'])
        score -= missing_pages * 10

        # Deduct for poor content ratio
        posts = report['posts_analysis']
        if posts['total_posts'] > 0:
            poor_content_ratio = len(posts['posts_under_min_length']) / posts['total_posts']
            score -= poor_content_ratio * 30

        return max(0, min(100, score))

    def get_priority_fixes(self) -> List[Dict[str, Any]]:
        """Get prioritized list of fixes needed"""
        priority_fixes = []

        # Sort issues by severity
        critical_issues = [i for i in self.issues if i['severity'] == 'critical']
        medium_issues = [i for i in self.issues if i['severity'] == 'medium']

        priority_fixes.extend(critical_issues)
        priority_fixes.extend(medium_issues)

        return priority_fixes
