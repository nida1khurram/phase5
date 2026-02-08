"""
Background scheduler for recurring tasks and reminders
"""
import logging
import threading
import time
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from ..services.recurring_task_service import run_scheduler

# Set up logging
logger = logging.getLogger(__name__)

class TaskScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler(daemon=True)
        self.is_running = False

    def start(self):
        """Start the background scheduler"""
        if not self.is_running:
            # Schedule the recurring task generator to run every hour
            self.scheduler.add_job(
                func=run_scheduler,
                trigger=IntervalTrigger(minutes=30),  # Run every 30 minutes
                id='recurring_task_generator',
                name='Generate recurring tasks and send reminders',
                replace_existing=True
            )
            
            # Also schedule it to run immediately when starting
            self.scheduler.add_job(
                func=run_scheduler,
                trigger='date',
                run_date=datetime.now(),
                id='immediate_scheduler_run',
                name='Immediate scheduler run'
            )
            
            self.scheduler.start()
            self.is_running = True
            logger.info("Task scheduler started")
            
            # Shut down the scheduler when exiting the app
            import atexit
            atexit.register(lambda: self.shutdown())

    def shutdown(self):
        """Shut down the background scheduler"""
        if self.is_running:
            self.scheduler.shutdown()
            self.is_running = False
            logger.info("Task scheduler shut down")

# Global scheduler instance
scheduler = TaskScheduler()

def start_scheduler():
    """Start the global scheduler"""
    scheduler.start()

def stop_scheduler():
    """Stop the global scheduler"""
    scheduler.shutdown()