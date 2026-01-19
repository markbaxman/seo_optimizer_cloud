#!/usr/bin/env python3
"""
WordPress AdSense Optimization Agent - Main Entry Point

Usage:
    python main.py --validate-config
    python main.py --audit
    python main.py --fix-pages
    python main.py --content --articles 5
    python main.py --full
    python main.py --quick-update
"""

import sys
import argparse
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.adsense_agent import AdSenseOptimizationAgent
from src.config import config
from src.utils.logger import AgentLogger

def main():
    parser = argparse.ArgumentParser(
        description='WordPress AdSense Optimization Agent',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --validate-config    # Test configuration
  python main.py --audit              # Run site audit only
  python main.py --fix-pages          # Create missing pages
  python main.py --content --articles 5  # Create 5 new articles
  python main.py --full               # Run all phases
  python main.py --quick-update       # Weekly content update
  python main.py --full --dry-run     # Test mode (no changes)
        """
    )

    # Action arguments
    parser.add_argument('--validate-config', action='store_true',
                       help='Validate configuration and test WordPress connection')
    parser.add_argument('--audit', action='store_true',
                       help='Run Phase 1: Audit & Analysis only')
    parser.add_argument('--fix-pages', action='store_true',
                       help='Run Phase 2: Fix critical issues (create pages)')
    parser.add_argument('--content', action='store_true',
                       help='Run Phase 3: Content creation & improvement')
    parser.add_argument('--full', action='store_true',
                       help='Run all phases (complete optimization)')
    parser.add_argument('--quick-update', action='store_true',
                       help='Quick weekly content update')

    # Options
    parser.add_argument('--articles', type=int, default=None,
                       help='Number of articles to create (default: from config)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Dry run mode - no changes to WordPress')

    args = parser.parse_args()

    # Setup logger
    logger = AgentLogger('Main', config.LOGS_DIR)

    # Banner
    logger.info("=" * 60)
    logger.info("  WordPress AdSense Optimization Agent for BudgieHub")
    logger.info("=" * 60)

    # Validate configuration
    if args.validate_config:
        logger.info("\nValidating configuration...")
        try:
            config.validate()
            logger.success("✓ Configuration is valid")

            # Test WordPress connection
            logger.info("Testing WordPress connection...")
            from src.wordpress_client import WordPressClient
            wp_client = WordPressClient(
                config.WORDPRESS_URL,
                config.WORDPRESS_USERNAME,
                config.WORDPRESS_APP_PASSWORD
            )

            if wp_client.test_connection():
                logger.success("✓ WordPress connection successful")
                user = wp_client.get_current_user()
                logger.info(f"  Connected as: {user.get('name', 'Unknown')}")
                logger.info(f"  Site: {config.WORDPRESS_URL}")
                return 0
            else:
                logger.error("✗ WordPress connection failed")
                return 1

        except Exception as e:
            logger.error(f"✗ Configuration error: {str(e)}")
            return 1

    # Check if any action specified
    if not any([args.audit, args.fix_pages, args.content, args.full, args.quick_update]):
        parser.print_help()
        return 0

    # Validate config before running
    try:
        config.validate()
    except Exception as e:
        logger.error(f"Configuration error: {str(e)}")
        logger.info("\nPlease check your .env file and ensure all required variables are set.")
        return 1

    # Initialize agent
    try:
        agent = AdSenseOptimizationAgent(dry_run=args.dry_run)
    except Exception as e:
        logger.error(f"Failed to initialize agent: {str(e)}")
        return 1

    # Run requested operations
    try:
        if args.full:
            # Run all phases
            results = agent.run_full_optimization()
            logger.success("\n✓ Full optimization complete!")

        elif args.quick_update:
            # Quick weekly update
            results = agent.quick_content_update()
            logger.success("\n✓ Quick update complete!")

        else:
            # Run individual phases
            if args.audit:
                logger.info("\nRunning Phase 1: Audit & Analysis...")
                results = agent.phase1_audit_and_analysis()
                logger.success("\n✓ Audit complete!")

            if args.fix_pages:
                logger.info("\nRunning Phase 2: Fix Critical Issues...")
                results = agent.phase2_fix_critical_issues()
                logger.success("\n✓ Pages created!")

            if args.content:
                logger.info("\nRunning Phase 3: Content Creation...")
                num_articles = args.articles or config.WEEKLY_NEW_ARTICLES
                results = agent.phase3_content_creation(num_new_articles=num_articles)
                logger.success("\n✓ Content created!")

        logger.info("\nCheck the reports/ directory for detailed results.")
        return 0

    except KeyboardInterrupt:
        logger.warning("\n\n⚠️  Operation cancelled by user")
        return 130

    except Exception as e:
        logger.error(f"\n❌ Error: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return 1

if __name__ == '__main__':
    sys.exit(main())
