#!/usr/bin/env python3
"""
Scheduler runner for daily financial news emails.
Runs as a daemon process to trigger daily emails at scheduled time.
"""

import sys
import time
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from main import FinancialNewsSystem
from src.utils.config_loader import config
from src.utils.logger import logger


def scheduled_job():
    """Job function that runs on schedule."""
    logger.info("=" * 80)
    logger.info("Scheduled job triggered")
    logger.info(f"Trigger time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 80)

    try:
        system = FinancialNewsSystem()
        success = system.run()

        if success:
            logger.info("✅ Scheduled job completed successfully")
        else:
            logger.error("❌ Scheduled job completed with errors")

    except Exception as e:
        logger.error(f"Scheduled job failed: {e}", exc_info=True)


def main():
    """Main scheduler runner."""
    logger.info("=" * 80)
    logger.info("Financial News Scheduler Starting")
    logger.info("=" * 80)

    # Get cron expression from config
    cron_expression = config.get_schedule_cron()
    logger.info(f"Schedule: {cron_expression}")

    # Parse cron expression (format: "minute hour day month day_of_week")
    parts = cron_expression.split()
    if len(parts) != 5:
        logger.error(f"Invalid cron expression: {cron_expression}")
        sys.exit(1)

    minute, hour, day, month, day_of_week = parts

    # Create scheduler
    scheduler = BlockingScheduler(timezone='America/New_York')

    # Add job
    trigger = CronTrigger(
        minute=minute,
        hour=hour,
        day=day,
        month=month,
        day_of_week=day_of_week,
        timezone='America/New_York'
    )

    scheduler.add_job(
        scheduled_job,
        trigger=trigger,
        id='daily_financial_news',
        name='Daily Financial News Email',
        replace_existing=True
    )

    # Log next run time
    next_run = scheduler.get_job('daily_financial_news').next_run_time
    logger.info(f"Next scheduled run: {next_run}")

    logger.info("Scheduler started. Press Ctrl+C to exit.")
    logger.info("=" * 80)

    try:
        # Start scheduler (blocking)
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped by user")
        scheduler.shutdown()
    except Exception as e:
        logger.error(f"Scheduler error: {e}", exc_info=True)
        scheduler.shutdown()
        sys.exit(1)


if __name__ == "__main__":
    main()
