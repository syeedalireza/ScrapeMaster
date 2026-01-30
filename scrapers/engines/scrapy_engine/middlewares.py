"""
Scrapy middlewares for proxy rotation, user agent rotation, etc.
"""

import logging
import random
from typing import Optional
from scrapy import signals
from scrapy.http import Request, Response

logger = logging.getLogger(__name__)


class ProxyMiddleware:
    """
    Middleware for rotating proxies
    """
    
    def __init__(self):
        self.proxy_manager = None
    
    @classmethod
    def from_crawler(cls, crawler):
        middleware = cls()
        crawler.signals.connect(middleware.spider_opened, signal=signals.spider_opened)
        return middleware
    
    def spider_opened(self, spider):
        """Initialize proxy manager when spider opens"""
        from api.core.config import settings
        
        if settings.PROXY_ROTATION_ENABLED:
            try:
                from scrapers.evasion.proxy_manager import ProxyManager
                self.proxy_manager = ProxyManager()
                logger.info("Proxy rotation enabled")
            except Exception as e:
                logger.warning(f"Failed to initialize proxy manager: {e}")
    
    def process_request(self, request: Request, spider):
        """Add proxy to request"""
        if self.proxy_manager:
            proxy = self.proxy_manager.get_random_proxy()
            if proxy:
                request.meta["proxy"] = proxy
                logger.debug(f"Using proxy: {proxy}")
    
    def process_exception(self, request: Request, exception, spider):
        """Handle proxy failures"""
        if self.proxy_manager and "proxy" in request.meta:
            # Mark proxy as failed
            proxy = request.meta["proxy"]
            self.proxy_manager.mark_proxy_failed(proxy)
            logger.warning(f"Proxy {proxy} failed, rotating...")


class RotateUserAgentMiddleware:
    """
    Middleware for rotating User-Agent headers
    """
    
    def __init__(self):
        self.user_agents = []
        self.ua_rotator = None
    
    @classmethod
    def from_crawler(cls, crawler):
        middleware = cls()
        crawler.signals.connect(middleware.spider_opened, signal=signals.spider_opened)
        return middleware
    
    def spider_opened(self, spider):
        """Initialize user agent rotator"""
        from api.core.config import settings
        
        if settings.USER_AGENT_ROTATION:
            try:
                from scrapers.evasion.user_agent_rotator import UserAgentRotator
                self.ua_rotator = UserAgentRotator()
                logger.info("User-Agent rotation enabled")
            except Exception as e:
                logger.warning(f"Failed to initialize UA rotator: {e}")
    
    def process_request(self, request: Request, spider):
        """Set random User-Agent for each request"""
        if self.ua_rotator:
            user_agent = self.ua_rotator.get_random_user_agent()
            request.headers["User-Agent"] = user_agent


class RetryMiddleware:
    """
    Enhanced retry middleware with exponential backoff
    """
    
    def __init__(self, max_retries=3):
        self.max_retries = max_retries
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(max_retries=crawler.settings.getint("RETRY_TIMES", 3))
    
    def process_response(self, request: Request, response: Response, spider):
        """Handle response and retry if needed"""
        if response.status in [429, 500, 502, 503, 504]:
            retry_count = request.meta.get("retry_count", 0)
            
            if retry_count < self.max_retries:
                retry_count += 1
                request.meta["retry_count"] = retry_count
                
                # Exponential backoff
                delay = 2 ** retry_count
                logger.info(f"Retrying {request.url} (attempt {retry_count}/{self.max_retries}) after {delay}s")
                
                # Clone request for retry
                retry_request = request.copy()
                retry_request.dont_filter = True
                return retry_request
            
            logger.error(f"Max retries reached for {request.url}")
        
        return response


class ThrottleMiddleware:
    """
    Middleware for intelligent request throttling
    """
    
    def __init__(self):
        self.domain_delays = {}
    
    def process_request(self, request: Request, spider):
        """Add delay between requests to same domain"""
        from api.core.config import settings
        import time
        from urllib.parse import urlparse
        
        domain = urlparse(request.url).netloc
        
        if domain in self.domain_delays:
            last_request_time = self.domain_delays[domain]
            elapsed = time.time() - last_request_time
            
            min_delay = settings.DOWNLOAD_DELAY
            if elapsed < min_delay:
                sleep_time = min_delay - elapsed
                time.sleep(sleep_time)
        
        self.domain_delays[domain] = time.time()
