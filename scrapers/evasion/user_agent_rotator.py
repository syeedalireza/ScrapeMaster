"""
User-Agent rotation for request diversity
"""

import logging
import random
from typing import List

logger = logging.getLogger(__name__)


class UserAgentRotator:
    """
    Rotates User-Agent headers to avoid detection
    """
    
    # Realistic User-Agent strings for different browsers
    USER_AGENTS = [
        # Chrome on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        
        # Chrome on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        
        # Firefox on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
        
        # Firefox on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
        
        # Safari on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
        
        # Edge on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        
        # Chrome on Linux
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    ]
    
    def __init__(self):
        self.user_agents = self.USER_AGENTS.copy()
        logger.info(f"Initialized with {len(self.user_agents)} User-Agent strings")
    
    def get_random_user_agent(self) -> str:
        """
        Get a random User-Agent string
        
        Returns:
            User-Agent string
        """
        ua = random.choice(self.user_agents)
        logger.debug(f"Selected User-Agent: {ua[:50]}...")
        return ua
    
    def get_browser_specific(self, browser: str = "chrome") -> str:
        """
        Get a User-Agent for a specific browser
        
        Args:
            browser: Browser type (chrome, firefox, safari, edge)
            
        Returns:
            User-Agent string for specified browser
        """
        browser = browser.lower()
        
        filtered_agents = [
            ua for ua in self.user_agents
            if browser in ua.lower()
        ]
        
        if filtered_agents:
            return random.choice(filtered_agents)
        
        # Fallback to any User-Agent
        return self.get_random_user_agent()
    
    def add_custom_user_agent(self, user_agent: str):
        """Add a custom User-Agent to the pool"""
        if user_agent and user_agent not in self.user_agents:
            self.user_agents.append(user_agent)
            logger.info(f"Added custom User-Agent: {user_agent[:50]}...")
