"""
Scrapy engine runner
"""

import logging
from typing import Dict, Any
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from scrapers.engines.scrapy_engine.spiders.generic_spider import GenericSpider

logger = logging.getLogger(__name__)


class ScrapyRunner:
    """
    Runs Scrapy spiders for scraping jobs
    """
    
    def run(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a Scrapy scraping job
        
        Args:
            job_data: Job configuration dictionary
            
        Returns:
            Results dictionary with success status and stats
        """
        logger.info(f"Starting Scrapy job for: {job_data['url']}")
        
        try:
            # Configure Scrapy settings
            settings = self._get_scrapy_settings(job_data)
            
            # Create crawler process
            process = CrawlerProcess(settings)
            
            # Add spider with job configuration
            process.crawl(
                GenericSpider,
                job_id=job_data["id"],
                start_url=job_data["url"],
                selectors=job_data.get("selectors", {}),
                config=job_data.get("config", {})
            )
            
            # Run spider (blocking)
            process.start()
            
            logger.info(f"Scrapy job completed: {job_data['id']}")
            
            return {
                "success": True,
                "engine": "scrapy",
                "job_id": job_data["id"],
                "items_count": 0,  # Will be updated by spider
                "errors_count": 0
            }
            
        except Exception as e:
            logger.error(f"Scrapy job failed: {e}", exc_info=True)
            return {
                "success": False,
                "engine": "scrapy",
                "job_id": job_data["id"],
                "error_message": str(e),
                "items_count": 0,
                "errors_count": 1
            }
    
    def _get_scrapy_settings(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate Scrapy settings for a job
        
        Args:
            job_data: Job configuration
            
        Returns:
            Scrapy settings dictionary
        """
        from api.core.config import settings as app_settings
        
        config = job_data.get("config", {})
        
        scrapy_settings = {
            # Basic Settings
            "BOT_NAME": "ScrapeMaster",
            "USER_AGENT": "ScrapeMaster/1.0 (+https://github.com/yourusername/scrapemaster)",
            
            # Concurrency
            "CONCURRENT_REQUESTS": config.get("concurrent_requests", app_settings.MAX_CONCURRENT_REQUESTS),
            "DOWNLOAD_DELAY": config.get("download_delay", app_settings.DOWNLOAD_DELAY),
            
            # Politeness
            "ROBOTSTXT_OBEY": app_settings.RESPECT_ROBOTS_TXT,
            "COOKIES_ENABLED": True,
            
            # Pipelines
            "ITEM_PIPELINES": {
                "scrapers.engines.scrapy_engine.pipelines.ValidationPipeline": 100,
                "scrapers.engines.scrapy_engine.pipelines.CleaningPipeline": 200,
                "scrapers.engines.scrapy_engine.pipelines.MongoDBPipeline": 300,
            },
            
            # Middlewares
            "DOWNLOADER_MIDDLEWARES": {
                "scrapers.engines.scrapy_engine.middlewares.ProxyMiddleware": 100,
                "scrapers.engines.scrapy_engine.middlewares.RotateUserAgentMiddleware": 110,
                "scrapers.engines.scrapy_engine.middlewares.RetryMiddleware": 120,
            },
            
            # Logging
            "LOG_LEVEL": "INFO",
            "LOG_ENABLED": True,
            
            # Performance
            "AUTOTHROTTLE_ENABLED": True,
            "AUTOTHROTTLE_START_DELAY": 1,
            "AUTOTHROTTLE_MAX_DELAY": 10,
            "AUTOTHROTTLE_TARGET_CONCURRENCY": 2.0,
            
            # Depth
            "DEPTH_LIMIT": config.get("max_depth", 2),
        }
        
        return scrapy_settings
