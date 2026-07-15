"""
Celery application configuration with beat schedule
Handles background tasks for breach scanning and notification dispatching
"""
from celery import Celery
import os
from dotenv import load_dotenv

load_dotenv()

# Create Celery app
celery_app = Celery(
    'breach_alert_system',
    broker=os.getenv('CELERY_BROKER_URL', 'redis://redis:6379/0'),
    backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://redis:6379/0'),
    include=['backend.scanner', 'backend.notifier']
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
)

# Beat schedule - periodic tasks
celery_app.conf.beat_schedule = {
    'scan-all-identifiers-every-5-minutes': {
        'task': 'backend.scanner.scan_all_identifiers',
        'schedule': 300.0,  # 5 minutes in seconds
    },
    'cleanup-old-alerts-daily': {
        'task': 'backend.scanner.cleanup_old_alerts',
        'schedule': 86400.0,  # 24 hours
    },
    'retry-failed-notifications-every-hour': {
        'task': 'backend.notifier.retry_failed_notifications',
        'schedule': 3600.0,  # 1 hour
    },
}

# Optional: Configure task routes for specific queues
celery_app.conf.task_routes = {
    'backend.scanner.scan_all_identifiers': {'queue': 'scanning'},
    'backend.scanner.check_breach': {'queue': 'scanning'},
    'backend.notifier.dispatch_breach_alert': {'queue': 'notifications'},
}
