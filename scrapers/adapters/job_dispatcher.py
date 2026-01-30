"""
Job dispatcher - Routes jobs to appropriate scraping engine
"""

import logging
from typing import Dict, Any
from urllib.parse import urlparse

from scrapers.adapters.engine_detector import EngineDetector
from scrapers.engines.scrapy_engine.runner import ScrapyRunner
from scrapers.engines.playwright_engine.runner import PlaywrightRunner

logger = logging.getLogger(__name__)


class JobDispatcher:
    """
    Dispatches scraping jobs to the appropriate engine
    """
    
    def __init__(self):
        self.engine_detector = EngineDetector()
        self.scrapy_runner = ScrapyRunner()
        self.playwright_runner = PlaywrightRunner()
    
    def execute_job(self, job_id: str) -> Dict[str, Any]:
        """
        Execute a scraping job
        
        Args:
            job_id: Job ID to execute
            
        Returns:
            Dictionary with execution results
        """
        logger.info(f"Executing job {job_id}")
        
        # Load job from database
        job_data = self._load_job(job_id)
        
        # Determine engine
        engine = job_data.get("engine", "auto")
        
        if engine == "auto":
            # Auto-detect best engine
            engine = self.engine_detector.detect_best_engine(job_data["url"])
            logger.info(f"Auto-detected engine: {engine} for {job_data['url']}")
        
        # Route to appropriate engine
        if engine == "scrapy":
            result = self.scrapy_runner.run(job_data)
        elif engine == "playwright":
            result = self.playwright_runner.run(job_data)
        else:
            raise ValueError(f"Unknown engine: {engine}")
        
        # Update job status
        self._update_job(job_id, result)
        
        return result
    
    def _load_job(self, job_id: str) -> Dict[str, Any]:
        """Load job data from database"""
        # Placeholder - actual implementation would query database
        from api.core.database import AsyncSessionLocal
        from api.models.job import Job
        from sqlalchemy import select
        import asyncio
        
        async def _get_job():
            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(Job).where(Job.id == job_id)
                )
                job = result.scalar_one_or_none()
                if not job:
                    raise ValueError(f"Job {job_id} not found")
                return job.to_dict()
        
        return asyncio.run(_get_job())
    
    def _update_job(self, job_id: str, result: Dict[str, Any]):
        """Update job status in database"""
        from api.core.database import AsyncSessionLocal
        from api.models.job import Job, JobStatus
        from sqlalchemy import select
        import asyncio
        
        async def _update():
            async with AsyncSessionLocal() as session:
                db_result = await session.execute(
                    select(Job).where(Job.id == job_id)
                )
                job = db_result.scalar_one_or_none()
                
                if job:
                    job.status = JobStatus.COMPLETED if result.get("success") else JobStatus.FAILED
                    job.items_scraped = result.get("items_count", 0)
                    job.items_failed = result.get("errors_count", 0)
                    job.error_message = result.get("error_message")
                    job.progress = 100.0
                    
                    await session.commit()
        
        asyncio.run(_update())
