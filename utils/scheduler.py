"""
Scheduler for periodic tasks in Smart Trading AI Assistant
"""

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import logging
from datetime import datetime
from typing import Dict, Callable
import pytz

logger = logging.getLogger(__name__)

class TaskScheduler:
    """Schedule and manage periodic tasks"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.scheduler = BlockingScheduler()
        self.timezone = pytz.timezone(config.get('market_hours', {}).get('timezone', 'US/Eastern'))
        self.tasks = {}
    
    def add_task(self, func: Callable, trigger: str, task_id: str, **trigger_args) -> None:
        """Add a task to the scheduler"""
        try:
            if trigger == 'cron':
                # Create cron trigger with timezone
                cron_trigger = CronTrigger(
                    timezone=self.timezone,
                    **trigger_args
                )
                self.scheduler.add_job(
                    func,
                    trigger=cron_trigger,
                    id=task_id,
                    name=task_id
                )
            elif trigger == 'interval':
                self.scheduler.add_job(
                    func,
                    trigger,
                    id=task_id,
                    name=task_id,
                    **trigger_args
                )
            
            self.tasks[task_id] = func
            logger.info(f"Added task: {task_id}")
        except Exception as e:
            logger.error(f"Error adding task {task_id}: {e}")
    
    def remove_task(self, task_id: str) -> None:
        """Remove a task from the scheduler"""
        try:
            self.scheduler.remove_job(task_id)
            if task_id in self.tasks:
                del self.tasks[task_id]
            logger.info(f"Removed task: {task_id}")
        except Exception as e:
            logger.error(f"Error removing task {task_id}: {e}")
    
    def start(self) -> None:
        """Start the scheduler"""
        try:
            logger.info("Starting task scheduler...")
            self.scheduler.start()
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user")
            self.shutdown()
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
    
    def shutdown(self) -> None:
        """Shutdown the scheduler"""
        try:
            self.scheduler.shutdown()
            logger.info("Scheduler shutdown complete")
        except Exception as e:
            logger.error(f"Error shutting down scheduler: {e}")
    
    def get_scheduled_jobs(self) -> list:
        """Get list of scheduled jobs"""
        try:
            jobs = self.scheduler.get_jobs()
            return [
                {
                    'id': job.id,
                    'name': job.name,
                    'next_run_time': job.next_run_time
                }
                for job in jobs
            ]
        except Exception as e:
            logger.error(f"Error getting scheduled jobs: {e}")
            return []

# Example tasks that would be implemented elsewhere
def refresh_stock_data():
    """Refresh stock market data"""
    logger.info(f"Refreshing stock data at {datetime.now()}")

def check_alerts():
    """Check for triggered alerts"""
    logger.info(f"Checking alerts at {datetime.now()}")

def retrain_models():
    """Retrain prediction models"""
    logger.info(f"Retraining models at {datetime.now()}")

def generate_reports():
    """Generate automated reports"""
    logger.info(f"Generating reports at {datetime.now()}")

if __name__ == "__main__":
    # Example usage
    config = {
        'market_hours': {
            'start': '09:30',
            'end': '16:00',
            'timezone': 'US/Eastern'
        }
    }
    
    scheduler = TaskScheduler(config)
    
    # Add example tasks
    # Stock data refresh every 30 minutes during market hours
    scheduler.add_task(
        refresh_stock_data,
        'cron',
        'refresh_stock_data',
        minute='*/30',
        hour='9-16',
        day_of_week='mon-fri'
    )
    
    # Check alerts every 15 minutes
    scheduler.add_task(
        check_alerts,
        'interval',
        'check_alerts',
        minutes=15
    )
    
    # Retrain models weekly
    scheduler.add_task(
        retrain_models,
        'cron',
        'retrain_models',
        day_of_week='sun',
        hour=2,
        minute=0
    )
    
    # Generate reports weekly
    scheduler.add_task(
        generate_reports,
        'cron',
        'generate_reports',
        day_of_week='fri',
        hour=17,
        minute=0
    )
    
    # Show scheduled jobs
    jobs = scheduler.get_scheduled_jobs()
    print("Scheduled jobs:")
    for job in jobs:
        print(f"  - {job['name']}: {job['next_run_time']}")
    
    # Note: Don't actually start the scheduler in this example
    # scheduler.start()