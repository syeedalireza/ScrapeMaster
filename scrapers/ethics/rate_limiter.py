"""
Rate limiting to prevent server overload
"""

import logging
import time
from typing import Dict
from collections import defaultdict
from threading import Lock

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Enforces rate limits per domain to be respectful to servers
    """
    
    def __init__(self):
        self.domain_timestamps: Dict[str, list] = defaultdict(list)
        self.domain_locks: Dict[str, Lock] = defaultdict(Lock)
        self.default_rate_limit = 2  # requests per second
    
    def wait_if_needed(self, url: str, rate_limit: float = None):
        """
        Wait if necessary to respect rate limits
        
        Args:
            url: Target URL
            rate_limit: Custom rate limit for this request (requests per second)
        """
        from urllib.parse import urlparse
        from api.core.config import settings
        
        domain = urlparse(url).netloc
        
        if rate_limit is None:
            rate_limit = settings.DEFAULT_RATE_LIMIT
        
        if rate_limit <= 0:
            return
        
        with self.domain_locks[domain]:
            now = time.time()
            window = 1.0  # 1 second window
            
            # Clean old timestamps
            self.domain_timestamps[domain] = [
                ts for ts in self.domain_timestamps[domain]
                if now - ts < window
            ]
            
            # Check if we need to wait
            if len(self.domain_timestamps[domain]) >= rate_limit:
                oldest = self.domain_timestamps[domain][0]
                wait_time = window - (now - oldest)
                
                if wait_time > 0:
                    logger.debug(f"Rate limiting: waiting {wait_time:.2f}s for {domain}")
                    time.sleep(wait_time)
            
            # Record this request
            self.domain_timestamps[domain].append(time.time())
    
    def get_stats(self, domain: str = None) -> dict:
        """
        Get rate limiting statistics
        
        Args:
            domain: Specific domain or None for all
            
        Returns:
            Statistics dictionary
        """
        if domain:
            return {
                "domain": domain,
                "requests_last_second": len(self.domain_timestamps.get(domain, []))
            }
        
        return {
            domain: len(timestamps)
            for domain, timestamps in self.domain_timestamps.items()
        }
    
    def reset_domain(self, domain: str):
        """
        Reset rate limiting for a domain
        
        Args:
            domain: Domain to reset
        """
        with self.domain_locks[domain]:
            self.domain_timestamps[domain] = []
            logger.info(f"Reset rate limiting for {domain}")


class AdaptiveRateLimiter(RateLimiter):
    """
    Rate limiter that adapts based on server responses
    """
    
    def __init__(self):
        super().__init__()
        self.domain_penalties: Dict[str, float] = defaultdict(lambda: 1.0)
    
    def adjust_rate(self, url: str, status_code: int):
        """
        Adjust rate limit based on response
        
        Args:
            url: Target URL
            status_code: HTTP status code received
        """
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        
        # Increase delay on rate limiting errors
        if status_code == 429:
            self.domain_penalties[domain] = min(self.domain_penalties[domain] * 2, 10.0)
            logger.warning(f"Rate limited by {domain}, increasing delay to {self.domain_penalties[domain]}x")
        
        # Decrease delay on successful responses
        elif status_code == 200:
            self.domain_penalties[domain] = max(self.domain_penalties[domain] * 0.95, 1.0)
    
    def wait_if_needed(self, url: str, rate_limit: float = None):
        """Wait with adaptive penalty"""
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        
        penalty = self.domain_penalties[domain]
        adjusted_rate = (rate_limit or self.default_rate_limit) / penalty
        
        super().wait_if_needed(url, adjusted_rate)
