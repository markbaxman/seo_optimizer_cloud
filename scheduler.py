#!/usr/bin/env python3
"""
Scheduler for WordPress AdSense Optimization Agent

This script runs the agent on a schedule for automated weekly content updates.
"""

import schedule
import time
import sys
from pathlib import Path
from datetime import datetime

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.adsense_agent import AdSenseOptimizationAgent
from src.config import config
from src.utils.logger import AgentLogger

logger = AgentLogger('Scheduler', config.LOGS_DIR)

def run_weekly_update():
    """Run weekly content update"""
    logger.info("\n" + "="*60)
    logger.info(f"Starting scheduled weekly update - {datetime.now()}")
    logger.info("="*60)

    try:
        # Validate config
        config.validate()

        # Initialize and run agent
        agent = AdSenseOptimizationAgent(dry_run=False)
        results = agent.quick_content_update()

        # Log summary
        logger.success(f"✓ Weekly update completed successfully")
        logger.info(f"Created {len(results['created_posts'])} new posts")
        logger.info(f"Updated {len(results['updated_posts'])} existing posts")

        if results.get('errors'):
            logger.warning(f"⚠️  {len(results['errors'])} errors occurred")

    except Exception as e:
        logger.error(f"❌ Weekly update failed: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())

def run_monthly_audit():
    """Run monthly full audit"""
    logger.info("\n" + "="*60)
    logger.info(f"Starting scheduled monthly audit - {datetime.now()}")
    logger.info("="*60)

    try:
        # Validate config
        config.validate()

        # Initialize and run agent
        agent = AdSenseOptimizationAgent(dry_run=False)
        results = agent.phase1_audit_and_analysis()

        # Log summary
        logger.success(f"✓ Monthly audit completed")
        logger.info(f"AdSense Readiness Score: {results['adsense_readiness_score']:.0f}/100")
        logger.info(f"Critical Issues: {len([i for i in results['issues'] if i['severity'] == 'critical'])}")

    except Exception as e:
        logger.error(f"❌ Monthly audit failed: {str(e)}")

def main():
    """Main scheduler loop"""
    logger.info("WordPress AdSense Optimization Agent - Scheduler")
    logger.info("="*60)

    # Schedule weekly content updates
    # Run every Monday at 9:00 AM
    schedule.every().monday.at("09:00").do(run_weekly_update)

    # Schedule monthly audits
    # Run on the 1st of each month at 10:00 AM
    schedule.every().day.at("10:00").do(
        lambda: run_monthly_audit() if datetime.now().day == 1 else None
    )

    logger.info("✓ Scheduler started")
    logger.info("Weekly updates: Every Monday at 9:00 AM")
    logger.info("Monthly audits: 1st of each month at 10:00 AM")
    logger.info("\nPress Ctrl+C to stop\n")

    # Optional: Run initial update on start
    logger.info("Running initial weekly update...")
    run_weekly_update()

    # Main loop
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

    except KeyboardInterrupt:
        logger.info("\n⚠️  Scheduler stopped by user")
        sys.exit(0)

if __name__ == '__main__':
    main()
