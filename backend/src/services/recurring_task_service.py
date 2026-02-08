"""
Service for handling recurring tasks and reminders
"""
import logging
from datetime import datetime, timedelta
from typing import List
from sqlmodel import Session, select
from ..models.task import Task
from ..models.user import User
from ..database import engine
from dateutil import rrule
from dateutil.parser import parse
from datetime import timezone

# Set up logging
logger = logging.getLogger(__name__)

def generate_recurring_tasks():
    """
    Generate new tasks from recurring task templates based on their recurrence rules
    """
    logger.info("Starting recurring task generation process")
    
    # Get all recurring tasks that haven't exceeded their end date
    with Session(engine) as session:
        recurring_tasks = session.exec(
            select(Task).where(
                Task.recurrence_rule.is_not(None),
                Task.recurrence_end_date >= datetime.now(timezone.utc)
            )
        ).all()
        
        created_count = 0
        
        for recurring_task in recurring_tasks:
            # Find the most recent instance of this recurring task
            # This is a simplified approach - in a real system you'd want to track instances differently
            new_instances = create_new_instance_if_needed(session, recurring_task)
            created_count += new_instances
            
        logger.info(f"Completed recurring task generation. Created {created_count} new task instances")


def create_new_instance_if_needed(session: Session, recurring_task: Task) -> int:
    """
    Check if a new instance of a recurring task should be created and create it if needed
    """
    # Determine the recurrence frequency
    if not recurring_task.recurrence_rule:
        return 0
    
    # Calculate the next occurrence based on the recurrence rule
    next_occurrence = calculate_next_occurrence(
        recurring_task.created_at, 
        recurring_task.recurrence_rule,
        recurring_task.recurrence_end_date
    )
    
    if not next_occurrence:
        return 0
    
    # Check if we need to create a new instance
    now = datetime.now(timezone.utc)
    if next_occurrence <= now:
        # Create a new instance of the recurring task
        new_task = Task(
            title=recurring_task.title,
            description=recurring_task.description,
            completed=False,  # New instances start as incomplete
            user_id=recurring_task.user_id,
            due_date=next_occurrence,  # Set due date to the next occurrence
            priority=recurring_task.priority,
            tags=recurring_task.tags,
            recurrence_rule=recurring_task.recurrence_rule,  # Carry over the recurrence rule
            recurrence_end_date=recurring_task.recurrence_end_date
        )
        
        session.add(new_task)
        session.commit()
        logger.info(f"Created new instance of recurring task {recurring_task.id} with ID {new_task.id}")
        return 1
    
    return 0


def calculate_next_occurrence(start_date: datetime, recurrence_rule: str, end_date: datetime = None) -> datetime:
    """
    Calculate the next occurrence of a recurring task based on its rule
    """
    now = datetime.now(timezone.utc)
    
    # Handle different recurrence rules
    if recurrence_rule == "daily":
        next_date = start_date + timedelta(days=1)
    elif recurrence_rule == "weekly":
        next_date = start_date + timedelta(weeks=1)
    elif recurrence_rule == "monthly":
        # Simple monthly calculation (same day of month)
        try:
            next_date = start_date.replace(month=start_date.month + 1)
        except ValueError:
            # Handle months with different numbers of days (e.g., Jan 31 -> Feb 28/29)
            if start_date.month == 12:
                next_date = start_date.replace(year=start_date.year + 1, month=1)
            else:
                next_date = start_date.replace(month=start_date.month + 1)
    elif recurrence_rule == "yearly":
        try:
            next_date = start_date.replace(year=start_date.year + 1)
        except ValueError:
            # Handle leap year edge cases (Feb 29)
            next_date = start_date.replace(year=start_date.year + 1, day=start_date.day - 1)
    else:
        logger.warning(f"Unknown recurrence rule: {recurrence_rule}")
        return None
    
    # Keep incrementing until we find a date that's in the future but before the end date
    while next_date < now:
        if end_date and next_date > end_date:
            return None  # Past the end date
        
        if recurrence_rule == "daily":
            next_date = next_date + timedelta(days=1)
        elif recurrence_rule == "weekly":
            next_date = next_date + timedelta(weeks=1)
        elif recurrence_rule == "monthly":
            try:
                next_date = next_date.replace(month=next_date.month + 1)
            except ValueError:
                if next_date.month == 12:
                    next_date = next_date.replace(year=next_date.year + 1, month=1)
                else:
                    next_date = next_date.replace(month=next_date.month + 1)
        elif recurrence_rule == "yearly":
            try:
                next_date = next_date.replace(year=next_date.year + 1)
            except ValueError:
                next_date = next_date.replace(year=next_date.year + 1, day=next_date.day - 1)
    
    # Check if the calculated date is past the end date
    if end_date and next_date > end_date:
        return None
    
    return next_date


def check_and_send_reminders():
    """
    Check for tasks that have upcoming due dates and send reminders
    """
    logger.info("Starting reminder check process")
    
    with Session(engine) as session:
        # Find tasks that are due within the next hour and not yet completed
        one_hour_from_now = datetime.now(timezone.utc) + timedelta(hours=1)
        due_soon_tasks = session.exec(
            select(Task).where(
                Task.due_date <= one_hour_from_now,
                Task.due_date >= datetime.now(timezone.utc),
                Task.completed == False
            )
        ).all()
        
        reminded_count = 0
        for task in due_soon_tasks:
            # In a real implementation, this would send an actual notification
            # For now, we'll just log that a reminder should be sent
            logger.info(f"Reminder needed for task {task.id}: '{task.title}' due at {task.due_date}")
            # send_notification(task)  # Placeholder for actual notification logic
            reminded_count += 1
            
        logger.info(f"Completed reminder check. Found {reminded_count} tasks due soon")


def process_due_tasks():
    """
    Process tasks that are currently due (past their due date and not completed)
    """
    logger.info("Starting due task processing")
    
    with Session(engine) as session:
        # Find tasks that are past due and not yet completed
        now = datetime.now(timezone.utc)
        overdue_tasks = session.exec(
            select(Task).where(
                Task.due_date < now,
                Task.completed == False
            )
        ).all()
        
        processed_count = 0
        for task in overdue_tasks:
            # Log that the task is overdue
            logger.info(f"Task {task.id} '{task.title}' is overdue (due: {task.due_date})")
            # In a real implementation, you might send overdue notifications
            processed_count += 1
            
        logger.info(f"Completed due task processing. Found {processed_count} overdue tasks")


# Background task runner functions
def run_scheduler():
    """
    Main function to run the recurring task scheduler
    This would typically be called by a background job scheduler like Celery or APScheduler
    """
    logger.info("Running scheduler tasks...")
    
    # Generate new instances of recurring tasks
    generate_recurring_tasks()
    
    # Check for and send reminders
    check_and_send_reminders()
    
    # Process any overdue tasks
    process_due_tasks()
    
    logger.info("Scheduler tasks completed")


if __name__ == "__main__":
    # This would be run periodically by a scheduler
    run_scheduler()