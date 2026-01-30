"""
Celery tasks for distributed scraping
"""

from celery import Celery
from typing import Dict, Any
import logging

from api.core.config import settings

logger = logging.getLogger(__name__)

# Initialize Celery
celery_app = Celery(
    "scrapemaster",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
    task_soft_time_limit=3000,  # 50 minutes soft limit
)


@celery_app.task(bind=True, name="scrapers.dispatch_scraping_job")
def dispatch_scraping_job(self, job_id: str):
    """
    Dispatch a scraping job to the appropriate engine
    
    Args:
        job_id: The job ID to process
    """
    logger.info(f"Dispatching scraping job: {job_id}")
    
    try:
        # Import here to avoid circular imports
        from scrapers.adapters.job_dispatcher import JobDispatcher
        
        dispatcher = JobDispatcher()
        result = dispatcher.execute_job(job_id)
        
        logger.info(f"Job {job_id} completed successfully")
        return result
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {str(e)}", exc_info=True)
        raise self.retry(exc=e, countdown=60, max_retries=3)


@celery_app.task(name="scrapers.proxy_health_check")
def check_proxy_health():
    """
    Periodic task to check proxy pool health
    """
    logger.info("Running proxy health check")
    
    try:
        from scrapers.evasion.proxy_manager import ProxyManager
        
        proxy_manager = ProxyManager()
        proxy_manager.check_all_proxies()
        
        logger.info("Proxy health check completed")
        
    except Exception as e:
        logger.error(f"Proxy health check failed: {str(e)}", exc_info=True)


@celery_app.task(name="scrapers.cleanup_old_data")
def cleanup_old_data():
    """
    Periodic task to clean up old scraped data
    """
    logger.info("Running data cleanup")
    
    try:
        from datetime import datetime, timedelta
        from api.core.database import mongo_db
        
        # Delete data older than 30 days
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        
        result = mongo_db.scraped_data.delete_many({
            "scraped_at": {"$lt": cutoff_date}
        })
        
        logger.info(f"Cleaned up {result.deleted_count} old records")
        
    except Exception as e:
        logger.error(f"Data cleanup failed: {str(e)}", exc_info=True)


# Configure periodic tasks
celery_app.conf.beat_schedule = {
    'proxy-health-check': {
        'task': 'scrapers.proxy_health_check',
        'schedule': 300.0,  # Every 5 minutes
    },
    'cleanup-old-data': {
        'task': 'scrapers.cleanup_old_data',
        'schedule': 86400.0,  # Every 24 hours
    },
}
