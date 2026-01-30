"""
Playwright engine runner for JavaScript-heavy sites
"""

import logging
from typing import Dict, Any
import asyncio
from playwright.async_api import async_playwright, Browser, Page

logger = logging.getLogger(__name__)


class PlaywrightRunner:
    """
    Runs Playwright for scraping JavaScript-heavy websites
    """
    
    def __init__(self):
        self.browser: Browser = None
    
    def run(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a Playwright scraping job
        
        Args:
            job_data: Job configuration dictionary
            
        Returns:
            Results dictionary with success status and data
        """
        logger.info(f"Starting Playwright job for: {job_data['url']}")
        
        try:
            # Run async scraping
            result = asyncio.run(self._run_async(job_data))
            
            logger.info(f"Playwright job completed: {job_data['id']}")
            return result
            
        except Exception as e:
            logger.error(f"Playwright job failed: {e}", exc_info=True)
            return {
                "success": False,
                "engine": "playwright",
                "job_id": job_data["id"],
                "error_message": str(e),
                "items_count": 0,
                "errors_count": 1
            }
    
    async def _run_async(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Async Playwright scraping execution
        
        Args:
            job_data: Job configuration
            
        Returns:
            Results dictionary
        """
        async with async_playwright() as playwright:
            # Launch browser with stealth mode
            browser = await self._launch_browser(playwright, job_data)
            
            try:
                # Create browser context with anti-detection
                context = await self._create_context(browser, job_data)
                
                # Create page
                page = await context.new_page()
                
                # Configure page
                await self._configure_page(page, job_data)
                
                # Navigate and scrape
                items = await self._scrape_page(page, job_data)
                
                # Store results
                await self._store_results(items, job_data)
                
                return {
                    "success": True,
                    "engine": "playwright",
                    "job_id": job_data["id"],
                    "items_count": len(items),
                    "errors_count": 0
                }
                
            finally:
                await browser.close()
    
    async def _launch_browser(self, playwright, job_data: Dict[str, Any]):
        """Launch browser with appropriate configuration"""
        
        config = job_data.get("config", {})
        
        launch_options = {
            "headless": config.get("headless", True),
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
            ]
        }
        
        # Use Chromium by default
        browser = await playwright.chromium.launch(**launch_options)
        logger.info("Browser launched successfully")
        
        return browser
    
    async def _create_context(self, browser: Browser, job_data: Dict[str, Any]):
        """Create browser context with anti-detection measures"""
        
        from scrapers.evasion.browser_fingerprint import BrowserFingerprint
        
        fingerprint = BrowserFingerprint()
        context_options = fingerprint.generate_context_options()
        
        # Add proxy if configured
        from api.core.config import settings
        if settings.PROXY_ENABLED:
            from scrapers.evasion.proxy_manager import ProxyManager
            proxy_manager = ProxyManager()
            proxy = proxy_manager.get_random_proxy()
            if proxy:
                context_options["proxy"] = {"server": proxy}
        
        context = await browser.new_context(**context_options)
        
        # Inject stealth scripts
        await fingerprint.inject_stealth_scripts(context)
        
        return context
    
    async def _configure_page(self, page: Page, job_data: Dict[str, Any]):
        """Configure page settings and event handlers"""
        
        config = job_data.get("config", {})
        
        # Set timeout
        page.set_default_timeout(config.get("timeout", 30000))
        
        # Block unnecessary resources for performance
        if config.get("block_media", True):
            await page.route("**/*.{png,jpg,jpeg,gif,svg,mp4,mp3,wav}", lambda route: route.abort())
        
        # Handle dialogs
        page.on("dialog", lambda dialog: dialog.dismiss())
    
    async def _scrape_page(self, page: Page, job_data: Dict[str, Any]) -> list:
        """
        Scrape data from page
        
        Args:
            page: Playwright page object
            job_data: Job configuration
            
        Returns:
            List of scraped items
        """
        items = []
        
        # Navigate to URL
        logger.info(f"Navigating to: {job_data['url']}")
        await page.goto(job_data["url"], wait_until="networkidle")
        
        # Wait for dynamic content to load
        await asyncio.sleep(2)
        
        selectors = job_data.get("selectors", {})
        
        if selectors:
            # Use provided selectors
            item_data = await self._extract_with_selectors(page, selectors)
        else:
            # Use ML-based extraction
            item_data = await self._ml_extract(page)
        
        item = {
            "job_id": job_data["id"],
            "url": page.url,
            "data": item_data
        }
        
        items.append(item)
        
        # Handle pagination/follow links if configured
        config = job_data.get("config", {})
        if config.get("follow_links", False):
            max_pages = config.get("max_pages", 10)
            # Implement pagination logic here
            pass
        
        return items
    
    async def _extract_with_selectors(self, page: Page, selectors: Dict[str, str]) -> Dict[str, Any]:
        """Extract data using CSS selectors"""
        
        data = {}
        
        for field_name, selector in selectors.items():
            try:
                # Try to get text content
                element = await page.query_selector(selector)
                if element:
                    data[field_name] = await element.text_content()
                else:
                    # Try getting all matching elements
                    elements = await page.query_selector_all(selector)
                    if elements:
                        data[field_name] = [await el.text_content() for el in elements]
                    else:
                        data[field_name] = None
            except Exception as e:
                logger.warning(f"Failed to extract '{field_name}' with selector '{selector}': {e}")
                data[field_name] = None
        
        return data
    
    async def _ml_extract(self, page: Page) -> Dict[str, Any]:
        """Use ML-based extraction when no selectors provided"""
        
        try:
            from ml.extractors.smart_selector import SmartExtractor
            
            html_content = await page.content()
            url = page.url
            
            extractor = SmartExtractor()
            return extractor.extract(html_content, url)
            
        except Exception as e:
            logger.warning(f"ML extraction failed: {e}")
            # Fallback to basic extraction
            return {
                "title": await page.title(),
                "text": await page.text_content("body")
            }
    
    async def _store_results(self, items: list, job_data: Dict[str, Any]):
        """Store scraped results in MongoDB"""
        
        from pymongo import MongoClient
        from api.core.config import settings
        from datetime import datetime
        
        try:
            client = MongoClient(settings.mongo_url)
            db = client[settings.MONGO_DB]
            collection = db["scraped_data"]
            
            for item in items:
                item["scraped_at"] = datetime.utcnow()
                item["metadata"] = {
                    "engine": "playwright",
                    "domain": self._extract_domain(item.get("url", ""))
                }
                collection.insert_one(item)
            
            client.close()
            logger.info(f"Stored {len(items)} items in MongoDB")
            
        except Exception as e:
            logger.error(f"Failed to store results: {e}")
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        from urllib.parse import urlparse
        try:
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return ""
