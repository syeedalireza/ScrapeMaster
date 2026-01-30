"""
Browser fingerprint randomization for anti-detection
"""

import logging
import random
from typing import Dict, Any

logger = logging.getLogger(__name__)


class BrowserFingerprint:
    """
    Generates randomized browser fingerprints to avoid detection
    """
    
    # Common screen resolutions
    SCREEN_RESOLUTIONS = [
        {"width": 1920, "height": 1080},
        {"width": 1366, "height": 768},
        {"width": 1536, "height": 864},
        {"width": 1440, "height": 900},
        {"width": 2560, "height": 1440},
    ]
    
    # Viewport sizes
    VIEWPORT_SIZES = [
        {"width": 1920, "height": 1080},
        {"width": 1366, "height": 768},
        {"width": 1536, "height": 864},
    ]
    
    # Languages
    LANGUAGES = [
        "en-US,en;q=0.9",
        "en-GB,en;q=0.9",
        "en-US,en;q=0.9,es;q=0.8",
    ]
    
    # Timezones
    TIMEZONES = [
        "America/New_York",
        "America/Los_Angeles",
        "Europe/London",
        "America/Chicago",
    ]
    
    def __init__(self):
        logger.info("Initialized BrowserFingerprint generator")
    
    def generate_context_options(self) -> Dict[str, Any]:
        """
        Generate Playwright browser context options with randomized fingerprint
        
        Returns:
            Dictionary of context options
        """
        viewport = random.choice(self.VIEWPORT_SIZES)
        screen = random.choice(self.SCREEN_RESOLUTIONS)
        
        options = {
            "viewport": viewport,
            "screen": screen,
            "locale": "en-US",
            "timezone_id": random.choice(self.TIMEZONES),
            "permissions": [],
            "geolocation": None,
            "color_scheme": random.choice(["light", "dark"]),
            "user_agent": self._get_user_agent(),
            "device_scale_factor": random.choice([1, 2]),
        }
        
        logger.debug(f"Generated fingerprint with viewport: {viewport}")
        
        return options
    
    def _get_user_agent(self) -> str:
        """Get a random User-Agent"""
        from scrapers.evasion.user_agent_rotator import UserAgentRotator
        rotator = UserAgentRotator()
        return rotator.get_random_user_agent()
    
    async def inject_stealth_scripts(self, context):
        """
        Inject stealth scripts to avoid detection
        
        Args:
            context: Playwright browser context
        """
        # Stealth script to prevent automation detection
        stealth_js = """
        // Override navigator properties
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
        
        // Override permissions
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications' ?
                Promise.resolve({ state: Notification.permission }) :
                originalQuery(parameters)
        );
        
        // Override plugins
        Object.defineProperty(navigator, 'plugins', {
            get: () => [
                {
                    0: {type: "application/x-google-chrome-pdf", suffixes: "pdf", description: "Portable Document Format"},
                    description: "Portable Document Format",
                    filename: "internal-pdf-viewer",
                    length: 1,
                    name: "Chrome PDF Plugin"
                }
            ],
        });
        
        // Override languages
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en']
        });
        
        // Chrome runtime
        window.chrome = {
            runtime: {}
        };
        """
        
        try:
            await context.add_init_script(stealth_js)
            logger.info("Injected stealth scripts")
        except Exception as e:
            logger.warning(f"Failed to inject stealth scripts: {e}")
    
    def randomize_mouse_movement(self) -> Dict[str, float]:
        """
        Generate randomized mouse movement parameters
        
        Returns:
            Dictionary with movement parameters
        """
        return {
            "steps": random.randint(10, 30),
            "duration": random.uniform(0.5, 2.0),
            "bezier_control": random.uniform(0.3, 0.7)
        }
    
    def random_delay(self) -> float:
        """
        Generate a random human-like delay
        
        Returns:
            Delay in seconds
        """
        # Human-like delays between 0.5 and 3 seconds
        return random.uniform(0.5, 3.0)
