#!/usr/bin/env python3
"""
WordPress AdSense Optimization Agent - Main Entry Point

This script runs the autonomous agent that optimizes your WordPress site
for Google AdSense approval.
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
    """Main entry point"""

    parser = argparse.ArgumentParser(
        description='WordPress AdSense Optimization Agent for BudgieHub',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run full optimization (all phases)
  python main.py --full

  # Run only audit (no changes)
  python main.py --audit

  # Run content creation only
  python main.py --content --articles 5

  # Run in dry-run mode (no changes to WordPress)
  python main.py --full --dry-run

  # Quick weekly update
  python main.py --quick-update
        """
    )

    parser.add_argument(
        '--full',
        action='store_true',
        help='Run full optimization (all 4 phases)'
    )

    parser.add_argument(
        '--audit',
        action='store_true',
        help='Run Phase 1: Audit & Analysis only'
    )

    parser.add_argument(
        '--fix-pages',
        action='store_true',
        help='Run Phase 2: Fix Critical Issues (create missing pages)'
    )

    parser.add_argument(
        '--content',
        action='store_true',
        help='Run Phase 3: Content Creation & Improvement'
    )

    parser.add_argument(
        '--quick-update',
        action='store_true',
        help='Quick weekly content update (for scheduled runs)'
    )

    parser.add_argument(
        '--articles',
        type=int,
        help='Number of new articles to create (default: from config)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Run in dry-run mode (no changes to WordPress)'
    )

    parser.add_argument(
        '--validate-config',
        action='store_true',
        help='Validate configuration and test connections'
    )

    args = parser.parse_args()

    # Show help if no arguments
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    # Validate configuration
    try:
        config.validate()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("\nPlease copy .env.example to .env and fill in your credentials.")
        sys.exit(1)

    # Config validation mode
    if args.validate_config:
        print("✓ Configuration validated successfully")
        print(f"WordPress URL: {config.WORDPRESS_URL}")
        print(f"Site Name: {config.SITE_NAME}")
        print(f"Testing WordPress connection...")

        try:
            from src.wordpress_client import WordPressClient
            wp = WordPressClient(
                config.WORDPRESS_URL,
                config.WORDPRESS_USERNAME,
                config.WORDPRESS_APP_PASSWORD
            )

            if wp.test_connection():
                user = wp.get_current_user()
                print(f"✓ Connected to WordPress as: {user['name']}")
                sys.exit(0)
            else:
                print("❌ Failed to connect to WordPress")
                sys.exit(1)

        except Exception as e:
            print(f"❌ Connection failed: {str(e)}")
            sys.exit(1)

    # Initialize agent
    try:
        agent = AdSenseOptimizationAgent(dry_run=args.dry_run)

    except Exception as e:
        print(f"❌ Failed to initialize agent: {str(e)}")
        sys.exit(1)

    # Run requested operations
    try:
        if args.full:
            # Run all phases
            results = agent.run_full_optimization()
            print("\n✓ Full optimization complete!")
            print(f"Check the reports directory for detailed results: {config.REPORTS_DIR}")

        elif args.audit:
            # Audit only
            results = agent.phase1_audit_and_analysis()
            print("\n✓ Audit complete!")
            print(f"AdSense Readiness Score: {results['adsense_readiness_score']:.0f}/100")

        elif args.fix_pages:
            # Fix critical issues
            results = agent.phase2_fix_critical_issues()
            print("\n✓ Critical issues fixed!")
            print(f"Created {len(results['created_pages'])} essential pages")

        elif args.content:
            # Content creation
            num_articles = args.articles if args.articles else None
            results = agent.phase3_content_creation(num_new_articles=num_articles)
            print("\n✓ Content creation complete!")
            print(f"Created: {len(results['created_posts'])} new posts")
            print(f"Updated: {len(results['updated_posts'])} existing posts")

        elif args.quick_update:
            # Quick weekly update
            results = agent.quick_content_update()
            print("\n✓ Quick update complete!")
            print(f"Created: {len(results['created_posts'])} new posts")

        else:
            parser.print_help()
            sys.exit(0)

        # Show error summary if any
        if results.get('errors'):
            print(f"\n⚠️  Encountered {len(results['errors'])} errors during execution")
            print("Check the log files for details")

    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user")
        sys.exit(130)

    except Exception as e:
        print(f"\n❌ Error during execution: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
