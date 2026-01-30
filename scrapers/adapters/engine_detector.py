"""
Engine detection - Determines optimal scraping engine for a URL
"""

import logging
import requests
from typing import Literal
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

EngineType = Literal["scrapy", "playwright"]


class EngineDetector:
    """
    Detects the best scraping engine for a given URL
    """
    
    # Sites known to require JavaScript rendering
    JAVASCRIPT_HEAVY_DOMAINS = [
        "facebook.com",
        "twitter.com", 
        "instagram.com",
        "linkedin.com",
        "reddit.com",
        "pinterest.com",
        "medium.com",
    ]
    
    # Indicators that a page is JavaScript-heavy
    JAVASCRIPT_INDICATORS = [
        b"<script src",
        b"React",
        b"Vue",
        b"Angular",
        b"__NEXT_DATA__",
        b"gatsby",
    ]
    
    def detect_best_engine(self, url: str) -> EngineType:
        """
        Detect the best engine for scraping a URL
        
        Args:
            url: Target URL to analyze
            
        Returns:
            "scrapy" or "playwright"
        """
        logger.info(f"Detecting best engine for: {url}")
        
        # Check domain first
        domain = self._extract_domain(url)
        if self._is_javascript_heavy_domain(domain):
            logger.info(f"Domain {domain} is known JavaScript-heavy - using Playwright")
            return "playwright"
        
        # Fetch and analyze page content
        try:
            response = requests.get(
                url,
                timeout=10,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            )
            
            if self._requires_javascript(response.content):
                logger.info("Page appears JavaScript-heavy - using Playwright")
                return "playwright"
            
        except Exception as e:
            logger.warning(f"Failed to analyze page: {e} - defaulting to Scrapy")
        
        logger.info("Page appears static - using Scrapy")
        return "scrapy"
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        parsed = urlparse(url)
        return parsed.netloc.replace("www.", "")
    
    def _is_javascript_heavy_domain(self, domain: str) -> bool:
        """Check if domain is known to be JavaScript-heavy"""
        return any(known_domain in domain for known_domain in self.JAVASCRIPT_HEAVY_DOMAINS)
    
    def _requires_javascript(self, content: bytes) -> bool:
        """
        Analyze page content to determine if JavaScript rendering is needed
        
        Args:
            content: Page HTML content
            
        Returns:
            True if JavaScript rendering is likely needed
        """
        # Check for common JavaScript frameworks
        for indicator in self.JAVASCRIPT_INDICATORS:
            if indicator in content:
                return True
        
        # Check script-to-content ratio
        total_length = len(content)
        script_content = content.count(b"<script")
        
        # If more than 20% of tags are script tags, likely JS-heavy
        if total_length > 0:
            script_ratio = script_content / total_length
            if script_ratio > 0.05:  # More than 5% script tags
                return True
        
        return False
