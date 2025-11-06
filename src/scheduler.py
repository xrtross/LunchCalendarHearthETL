"""
Scheduler Module
Schedules the ETL process to run automatically
"""

import logging
from datetime import datetime, timedelta
from typing import Callable
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from dateutil.relativedelta import relativedelta


logger = logging.getLogger(__name__)


class CalendarETLScheduler:
    """Schedules the meal calendar ETL process"""

    def __init__(self, days_before_month: int = 3, run_time: str = "09:00"):
        """
        Initialize the scheduler

        Args:
            days_before_month: Number of days before month to run
            run_time: Time of day to run (HH:MM format)
        """
        self.days_before_month = days_before_month
        self.run_time = run_time
        self.scheduler = BlockingScheduler()

    def schedule_monthly_job(self, job_function: Callable):
        """
        Schedule a job to run X days before each month

        Args:
            job_function: Function to call when job runs
        """
        # Calculate the next run date
        next_run = self._calculate_next_run()

        logger.info(f"Scheduling job to run {self.days_before_month} days before each month at {self.run_time}")
        logger.info(f"Next scheduled run: {next_run}")

        # Parse run time
        hour, minute = map(int, self.run_time.split(':'))

        # Add job that runs daily and checks if it should execute
        self.scheduler.add_job(
            func=lambda: self._conditional_run(job_function),
            trigger=CronTrigger(hour=hour, minute=minute),
            id='daily_check',
            name='Daily check for ETL execution',
            replace_existing=True
        )

    def _conditional_run(self, job_function: Callable):
        """
        Check if today is within the execution window and run if so

        Args:
            job_function: Function to execute
        """
        if self._should_run_today():
            logger.info("Within execution window, running ETL job")
            try:
                job_function()
            except Exception as e:
                logger.error(f"ETL job failed: {e}", exc_info=True)
        else:
            logger.debug("Not within execution window, skipping")

    def _should_run_today(self) -> bool:
        """
        Check if today is within the execution window

        Returns:
            True if should run today
        """
        now = datetime.now()
        next_month = (now + relativedelta(months=1)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        days_until_next_month = (next_month - now).days

        should_run = days_until_next_month <= self.days_before_month

        if should_run:
            logger.info(f"Within execution window: {days_until_next_month} days until next month")
        else:
            logger.debug(f"Outside execution window: {days_until_next_month} days until next month")

        return should_run

    def _calculate_next_run(self) -> datetime:
        """
        Calculate the next scheduled run date

        Returns:
            Next run datetime
        """
        now = datetime.now()
        next_month = (now + relativedelta(months=1)).replace(day=1)
        target_date = next_month - timedelta(days=self.days_before_month)

        # Parse run time
        hour, minute = map(int, self.run_time.split(':'))
        target_date = target_date.replace(hour=hour, minute=minute, second=0, microsecond=0)

        # If the target date has passed, calculate for next month
        if target_date < now:
            next_month = (now + relativedelta(months=2)).replace(day=1)
            target_date = next_month - timedelta(days=self.days_before_month)
            target_date = target_date.replace(hour=hour, minute=minute, second=0, microsecond=0)

        return target_date

    def run_once_now(self, job_function: Callable):
        """
        Run the job once immediately (for testing)

        Args:
            job_function: Function to execute
        """
        logger.info("Running job immediately (manual trigger)")
        try:
            job_function()
            logger.info("Job completed successfully")
        except Exception as e:
            logger.error(f"Job failed: {e}", exc_info=True)
            raise

    def start(self):
        """Start the scheduler (blocking)"""
        logger.info("Starting scheduler...")
        logger.info(f"Next run: {self._calculate_next_run()}")

        try:
            self.scheduler.start()
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user")
            self.scheduler.shutdown()
        except Exception as e:
            logger.error(f"Scheduler error: {e}", exc_info=True)
            raise

    def shutdown(self):
        """Shutdown the scheduler"""
        logger.info("Shutting down scheduler")
        self.scheduler.shutdown()

    def list_jobs(self):
        """List all scheduled jobs"""
        jobs = self.scheduler.get_jobs()
        logger.info(f"Scheduled jobs ({len(jobs)}):")
        for job in jobs:
            logger.info(f"  - {job.name} (next run: {job.next_run_time})")
        return jobs
