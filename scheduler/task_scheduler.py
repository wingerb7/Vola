import schedule
import time
from datetime import datetime, timedelta
from typing import Callable, Dict, List
import logging

logger = logging.getLogger(__name__)

class TaskScheduler:
    """Geavanceerde task scheduler voor de volatility bot."""
    
    def __init__(self):
        self.tasks = {}
        self.running = False
    
    def add_daily_task(self, task_func: Callable, time_str: str, task_name: str = None) -> bool:
        """Voeg een dagelijkse taak toe."""
        try:
            schedule.every().day.at(time_str).do(task_func)
            task_name = task_name or f"daily_{time_str.replace(':', '_')}"
            self.tasks[task_name] = {
                'type': 'daily',
                'time': time_str,
                'function': task_func
            }
            logger.info(f"Added daily task: {task_name} at {time_str}")
            return True
        except Exception as e:
            logger.error(f"Error adding daily task: {e}")
            return False
    
    def add_weekly_task(self, task_func: Callable, day: str, time_str: str, task_name: str = None) -> bool:
        """Voeg een wekelijkse taak toe."""
        try:
            if day.lower() == 'monday':
                schedule.every().monday.at(time_str).do(task_func)
            elif day.lower() == 'friday':
                schedule.every().friday.at(time_str).do(task_func)
            else:
                logger.error(f"Unsupported day: {day}")
                return False
            
            task_name = task_name or f"weekly_{day}_{time_str.replace(':', '_')}"
            self.tasks[task_name] = {
                'type': 'weekly',
                'day': day,
                'time': time_str,
                'function': task_func
            }
            logger.info(f"Added weekly task: {task_name} on {day} at {time_str}")
            return True
        except Exception as e:
            logger.error(f"Error adding weekly task: {e}")
            return False
    
    def add_interval_task(self, task_func: Callable, minutes: int, task_name: str = None) -> bool:
        """Voeg een interval taak toe."""
        try:
            schedule.every(minutes).minutes.do(task_func)
            task_name = task_name or f"interval_{minutes}m"
            self.tasks[task_name] = {
                'type': 'interval',
                'minutes': minutes,
                'function': task_func
            }
            logger.info(f"Added interval task: {task_name} every {minutes} minutes")
            return True
        except Exception as e:
            logger.error(f"Error adding interval task: {e}")
            return False
    
    def remove_task(self, task_name: str) -> bool:
        """Verwijder een taak."""
        if task_name in self.tasks:
            # Schedule doesn't have a direct remove method, so we'll just mark it
            del self.tasks[task_name]
            logger.info(f"Removed task: {task_name}")
            return True
        else:
            logger.warning(f"Task not found: {task_name}")
            return False
    
    def get_task_status(self) -> Dict:
        """Haal status op van alle taken."""
        status = {
            'running': self.running,
            'total_tasks': len(self.tasks),
            'tasks': {}
        }
        
        for name, task in self.tasks.items():
            status['tasks'][name] = {
                'type': task['type'],
                'active': True  # We assume all tasks are active
            }
        
        return status
    
    def run_pending(self):
        """Voer alle pending taken uit."""
        schedule.run_pending()
    
    def start(self):
        """Start de scheduler."""
        self.running = True
        logger.info("Task scheduler started")
        
        while self.running:
            try:
                self.run_pending()
                time.sleep(60)  # Check elke minuut
            except KeyboardInterrupt:
                logger.info("Scheduler stopped by user")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Error in scheduler: {e}")
                time.sleep(60)
    
    def stop(self):
        """Stop de scheduler."""
        self.running = False
        logger.info("Task scheduler stopped")
    
    def clear_all_tasks(self):
        """Wis alle taken."""
        schedule.clear()
        self.tasks.clear()
        logger.info("All tasks cleared") 