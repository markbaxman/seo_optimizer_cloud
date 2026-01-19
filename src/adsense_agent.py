"""Main WordPress AdSense Optimization Agent"""

from typing import Dict, Any, List
from datetime import datetime
import time

from .wordpress_client import WordPressClient
from .agents.content_analyzer import ContentAnalyzer
from .agents.page_generator import PageGenerator
from .agents.content_generator import ContentGenerator
from .agents.image_fetcher import ImageFetcher
from .agents.seo_optimizer import SEOOptimizer
from .utils.logger import AgentLogger
from .utils.reporter import ReportGenerator
from .config import config

class AdSenseOptimizationAgent:
    """Main orchestrator for WordPress AdSense optimization"""

    def __init__(self, dry_run: bool = False):
        """
        Initialize the AdSense Optimization Agent

        Args:
            dry_run: If True, will not make changes to WordPress
        """
        self.dry_run = dry_run or config.DRY_RUN
        self.logger = AgentLogger('AdSenseAgent', config.LOGS_DIR)
        self.reporter = ReportGenerator(config.REPORTS_DIR)

        # Initialize WordPress client
        self.logger.info(f"Connecting to WordPress site: {config.WORDPRESS_URL}")
        self.wp_client = WordPressClient(
            config.WORDPRESS_URL,
            config.WORDPRESS_USERNAME,
            config.WORDPRESS_APP_PASSWORD
        )

        # Test connection
        if not self.wp_client.test_connection():
            raise Exception("Failed to connect to WordPress. Check credentials.")

        self.logger.success("Connected to WordPress successfully")

        # Initialize agent modules
        self.content_analyzer = ContentAnalyzer(self.wp_client)
        self.page_generator = PageGenerator(self.wp_client)
        self.content_generator = ContentGenerator(
            self.wp_client,
            config.ANTHROPIC_API_KEY
        )
        self.image_fetcher = ImageFetcher(
            self.wp_client,
            config.UNSPLASH_ACCESS_KEY
        )
        self.seo_optimizer = SEOOptimizer(self.wp_client)

        # Activity tracking
        self.activity_log = []

    def run_full_optimization(self) -> Dict[str, Any]:
        """Run all optimization phases"""

        self.logger.info("\n" + "="*60)
        self.logger.info("Starting Full AdSense Optimization")
        self.logger.info("="*60 + "\n")

        if self.dry_run:
            self.logger.warning("⚠️  DRY RUN MODE - No changes will be made to WordPress")

        results = {
            'timestamp': datetime.now().isoformat(),
            'dry_run': self.dry_run,
            'phase1_audit': None,
            'phase2_fixes': None,
            'phase3_content': None,
            'phase4_automation_setup': None
        }

        # Phase 1: Audit & Analysis
        results['phase1_audit'] = self.phase1_audit_and_analysis()

        # Phase 2: Fix Critical Issues
        results['phase2_fixes'] = self.phase2_fix_critical_issues()

        # Phase 3: Content Creation & Improvement
        results['phase3_content'] = self.phase3_content_creation()

        # Phase 4: Setup automation (just log recommendations)
        results['phase4_automation_setup'] = self.phase4_setup_automation()

        # Generate final report
        self.logger.info("\n" + "="*60)
        self.logger.info("Optimization Complete!")
        self.logger.info("="*60)

        return results

    def phase1_audit_and_analysis(self) -> Dict[str, Any]:
        """Phase 1: Audit & Analysis"""

        self.logger.phase("PHASE 1: AUDIT & ANALYSIS")

        self.logger.info("Analyzing all posts and pages...")
        audit_results = self.content_analyzer.analyze_all()

        # Generate audit report
        report_path = self.reporter.generate_audit_report(audit_results)
        self.logger.success(f"Audit report generated: {report_path}")

        # Log summary
        score = audit_results['adsense_readiness_score']
        self.logger.info(f"\n📊 AdSense Readiness Score: {score:.0f}/100")

        posts_analysis = audit_results['posts_analysis']
        self.logger.info(f"Total Posts: {posts_analysis['total_posts']}")
        self.logger.info(f"Healthy Posts: {len(posts_analysis['healthy_posts'])}")
        self.logger.info(f"Posts Needing Work: {len(posts_analysis['posts_under_min_length'])}")

        issues = audit_results['issues']
        critical = len([i for i in issues if i['severity'] == 'critical'])
        medium = len([i for i in issues if i['severity'] == 'medium'])
        self.logger.info(f"Critical Issues: {critical}")
        self.logger.info(f"Medium Issues: {medium}")

        return audit_results

    def phase2_fix_critical_issues(self) -> Dict[str, Any]:
        """Phase 2: Fix Critical Issues"""

        self.logger.phase("PHASE 2: FIX CRITICAL ISSUES")

        results = {
            'timestamp': datetime.now().isoformat(),
            'created_pages': [],
            'errors': [],
            'actions': []
        }

        # Create missing essential pages
        self.logger.info("Creating missing essential pages...")

        if not self.dry_run:
            try:
                page_results = self.page_generator.generate_all_required_pages()

                results['created_pages'] = page_results['created_pages']

                for page in page_results['created_pages']:
                    self.logger.success(f"Created page: {page['title']}")
                    results['actions'].append(f"Created essential page: {page['title']}")

                for page_name in page_results['existing_pages']:
                    self.logger.info(f"Page already exists: {page_name}")

                for error in page_results['errors']:
                    self.logger.error(f"Failed to create {error['page']}: {error['error']}")
                    results['errors'].append(error)

            except Exception as e:
                self.logger.error(f"Error creating pages: {str(e)}")
                results['errors'].append({'message': str(e), 'context': 'page_generation'})
        else:
            self.logger.info("[DRY RUN] Would create missing essential pages")
            results['actions'].append("[DRY RUN] Would create missing pages")

        # Improve navigation
        self.logger.info("Analyzing site navigation...")
        nav_results = self.page_generator.improve_site_navigation()

        for rec in nav_results['recommendations']:
            self.logger.info(f"💡 {rec}")

        # Generate activity report
        results['phase'] = 'Phase 2: Fix Critical Issues'
        report_path = self.reporter.generate_activity_report(results)
        self.logger.success(f"Phase 2 report generated: {report_path}")

        return results

    def phase3_content_creation(self, num_new_articles: int = None) -> Dict[str, Any]:
        """Phase 3: Content Creation & Improvement"""

        self.logger.phase("PHASE 3: CONTENT CREATION & IMPROVEMENT")

        if num_new_articles is None:
            num_new_articles = config.WEEKLY_NEW_ARTICLES

        results = {
            'timestamp': datetime.now().isoformat(),
            'created_posts': [],
            'updated_posts': [],
            'errors': [],
            'actions': []
        }

        # Initialize SEO optimizer
        self.logger.info("Initializing SEO optimizer...")
        self.seo_optimizer.initialize()

        # Get existing posts
        existing_posts = self.wp_client.get_posts(per_page=100)
        existing_topics = [post['title']['rendered'] for post in existing_posts]

        # 1. Generate new article topics
        self.logger.info(f"Generating {num_new_articles} new article topics...")

        try:
            new_topics = self.content_generator.generate_topic_ideas(
                existing_topics,
                count=num_new_articles
            )

            self.logger.info(f"Generated {len(new_topics)} topic ideas:")
            for i, topic in enumerate(new_topics, 1):
                self.logger.info(f"  {i}. {topic}")

        except Exception as e:
            self.logger.error(f"Failed to generate topics: {str(e)}")
            new_topics = []
            results['errors'].append({'message': str(e), 'context': 'topic_generation'})

        # 2. Create new articles
        for topic in new_topics[:num_new_articles]:
            self.logger.info(f"\nCreating article: {topic}")

            try:
                # Generate article content
                article_data = self.content_generator.generate_article(
                    topic,
                    target_length=config.TARGET_CONTENT_LENGTH,
                    related_posts=existing_posts[:5]
                )

                self.logger.success(f"Generated {article_data['word_count']} words")

                # Fetch and add images
                self.logger.info("Fetching images from Unsplash...")
                images = self.image_fetcher.fetch_images_for_article(
                    topic,
                    count=config.MIN_IMAGES_PER_POST
                )

                self.logger.success(f"Fetched {len(images)} images")

                # Add images to content
                if images:
                    article_data['content'] = self.image_fetcher.add_images_to_content(
                        article_data['content'],
                        images
                    )

                # Optimize for SEO
                self.logger.info("Optimizing for SEO...")
                optimized = self.seo_optimizer.optimize_post_for_seo(
                    {'id': 0, 'title': {'rendered': topic}, 'content': {'rendered': article_data['content']}},
                    main_keyword=topic.split()[0] if topic.split() else topic
                )

                article_data['content'] = optimized['content']

                # Create post in WordPress
                if not self.dry_run:
                    post = self.wp_client.create_post(
                        title=article_data['title'],
                        content=article_data['content'],
                        status='draft',  # Set to draft for review
                        excerpt=article_data.get('meta_description', '')
                    )

                    # Set featured image
                    if images:
                        self.image_fetcher.set_featured_image(post['id'], images)

                    self.logger.success(f"✓ Created post (ID: {post['id']}): {post['title']['rendered']}")

                    results['created_posts'].append({
                        'id': post['id'],
                        'title': post['title']['rendered'],
                        'url': post['link'],
                        'word_count': article_data['word_count'],
                        'images': len(images)
                    })

                else:
                    self.logger.info(f"[DRY RUN] Would create post: {topic}")
                    results['created_posts'].append({
                        'title': topic,
                        'word_count': article_data['word_count'],
                        'images': len(images)
                    })

                results['actions'].append(f"Created new article: {topic}")

                # Add delay between articles
                time.sleep(2)

            except Exception as e:
                self.logger.error(f"Failed to create article '{topic}': {str(e)}")
                results['errors'].append({
                    'message': str(e),
                    'context': f'Creating article: {topic}'
                })

        # 3. Improve weak existing posts
        self.logger.info("\n" + "-"*60)
        self.logger.info("Analyzing existing posts for improvements...")

        # Get posts under minimum length
        analyzer_results = self.content_analyzer.analyze_all_posts()
        weak_posts = analyzer_results['posts_under_min_length'][:5]  # Limit to 5 per run

        self.logger.info(f"Found {len(weak_posts)} posts needing improvement (fixing top 5)")

        for weak_post_info in weak_posts:
            try:
                post_id = weak_post_info['id']
                post = self.wp_client.get_post(post_id)

                self.logger.info(f"\nImproving: {post['title']['rendered']}")

                # Identify issues
                issues = []
                if weak_post_info['word_count'] < config.MIN_CONTENT_LENGTH:
                    issues.append(f"Content too short ({weak_post_info['word_count']} words)")

                post_analysis = self.content_analyzer.analyze_single_post(post)

                if post_analysis['headings_count'] < 3:
                    issues.append("Not enough headings")
                if post_analysis['images_count'] < config.MIN_IMAGES_PER_POST:
                    issues.append(f"Only {post_analysis['images_count']} images")
                if post_analysis['internal_links_count'] == 0:
                    issues.append("No internal links")

                # Improve the post
                improved = self.content_generator.improve_article(post, issues)

                # Add more images if needed
                if post_analysis['images_count'] < config.MIN_IMAGES_PER_POST:
                    new_images = self.image_fetcher.fetch_images_for_article(
                        post['title']['rendered'],
                        count=config.MIN_IMAGES_PER_POST - post_analysis['images_count']
                    )

                    if new_images:
                        improved['content'] = self.image_fetcher.add_images_to_content(
                            improved['content'],
                            new_images
                        )

                # Update post in WordPress
                if not self.dry_run:
                    self.wp_client.update_post(
                        post_id,
                        content=improved['content']
                    )

                    self.logger.success(f"✓ Updated post: {post['title']['rendered']}")

                    results['updated_posts'].append({
                        'id': post_id,
                        'title': post['title']['rendered'],
                        'improvements': issues,
                        'new_word_count': improved['word_count']
                    })
                else:
                    self.logger.info(f"[DRY RUN] Would update post: {post['title']['rendered']}")
                    results['updated_posts'].append({
                        'title': post['title']['rendered'],
                        'improvements': issues
                    })

                results['actions'].append(f"Improved post: {post['title']['rendered']}")

                time.sleep(2)

            except Exception as e:
                self.logger.error(f"Failed to improve post {weak_post_info['id']}: {str(e)}")
                results['errors'].append({
                    'message': str(e),
                    'context': f"Improving post {weak_post_info['id']}"
                })

        # Generate activity report
        results['phase'] = 'Phase 3: Content Creation & Improvement'
        report_path = self.reporter.generate_activity_report(results)
        self.logger.success(f"\nPhase 3 report generated: {report_path}")

        return results

    def phase4_setup_automation(self) -> Dict[str, Any]:
        """Phase 4: Setup Automation (recommendations only)"""

        self.logger.phase("PHASE 4: AUTOMATION SETUP")

        self.logger.info("Automation recommendations:")
        self.logger.info("1. Use the scheduler.py script to run weekly optimizations")
        self.logger.info("2. Set up a cron job or systemd timer to run the agent weekly")
        self.logger.info("3. Monitor the logs and reports directories for activity")
        self.logger.info("4. Review draft posts before publishing")

        return {
            'timestamp': datetime.now().isoformat(),
            'recommendations': [
                'Schedule weekly runs using scheduler.py',
                'Review generated content before publishing',
                'Monitor reports for optimization opportunities',
                'Keep API credentials secure'
            ]
        }

    def quick_content_update(self) -> Dict[str, Any]:
        """Quick weekly content update (for scheduled runs)"""

        self.logger.info("Running quick content update...")

        return self.phase3_content_creation(num_new_articles=config.WEEKLY_NEW_ARTICLES)
