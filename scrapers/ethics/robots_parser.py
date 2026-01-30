"""
robots.txt parser and compliance checker
"""

import logging
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin, urlparse
from typing import Optional
import requests

logger = logging.getLogger(__name__)


class RobotsParser:
    """
    Parses and enforces robots.txt rules
    """
    
    def __init__(self):
        self.parsers = {}  # Cache parsers by domain
    
    def can_fetch(self, url: str, user_agent: str = "*") -> bool:
        """
        Check if URL can be fetched according to robots.txt
        
        Args:
            url: Target URL to check
            user_agent: User-agent to check for
            
        Returns:
            True if allowed, False otherwise
        """
        from api.core.config import settings
        
        if not settings.RESPECT_ROBOTS_TXT:
            logger.debug("robots.txt compliance disabled in settings")
            return True
        
        domain = self._extract_domain(url)
        
        # Get or create parser for this domain
        if domain not in self.parsers:
            self._load_robots_txt(domain)
        
        parser = self.parsers.get(domain)
        
        if not parser:
            # If robots.txt couldn't be loaded, allow by default
            logger.warning(f"No robots.txt parser for {domain}, allowing by default")
            return True
        
        allowed = parser.can_fetch(user_agent, url)
        
        if not allowed:
            logger.info(f"URL blocked by robots.txt: {url}")
        
        return allowed
    
    def get_crawl_delay(self, url: str, user_agent: str = "*") -> Optional[float]:
        """
        Get crawl delay from robots.txt
        
        Args:
            url: Target URL
            user_agent: User-agent to check for
            
        Returns:
            Crawl delay in seconds or None
        """
        domain = self._extract_domain(url)
        
        if domain not in self.parsers:
            self._load_robots_txt(domain)
        
        parser = self.parsers.get(domain)
        
        if parser:
            return parser.crawl_delay(user_agent)
        
        return None
    
    def _load_robots_txt(self, domain: str):
        """
        Load and parse robots.txt for a domain
        
        Args:
            domain: Domain to load robots.txt for
        """
        robots_url = f"https://{domain}/robots.txt"
        
        try:
            logger.info(f"Loading robots.txt from {robots_url}")
            
            parser = RobotFileParser()
            parser.set_url(robots_url)
            
            # Fetch robots.txt with timeout
            response = requests.get(robots_url, timeout=10)
            
            if response.status_code == 200:
                # Parse the content
                parser.parse(response.text.splitlines())
                self.parsers[domain] = parser
                logger.info(f"Successfully loaded robots.txt for {domain}")
            else:
                logger.warning(f"robots.txt returned status {response.status_code} for {domain}")
                self.parsers[domain] = None
                
        except Exception as e:
            logger.warning(f"Failed to load robots.txt for {domain}: {e}")
            self.parsers[domain] = None
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        parsed = urlparse(url)
        return parsed.netloc
    
    def is_sitemap_allowed(self, url: str) -> bool:
        """
        Check if sitemap scraping is allowed
        
        Args:
            url: Sitemap URL
            
        Returns:
            True if allowed
        """
        return self.can_fetch(url, user_agent="*")
    
    def get_sitemaps(self, domain: str) -> list:
        """
        Get sitemap URLs from robots.txt
        
        Args:
            domain: Domain to get sitemaps for
            
        Returns:
            List of sitemap URLs
        """
        if domain not in self.parsers:
            self._load_robots_txt(domain)
        
        parser = self.parsers.get(domain)
        
        if parser and hasattr(parser, 'sitemaps'):
            return parser.sitemaps()
        
        return []
