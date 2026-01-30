"""
Generic Scrapy spider for flexible data extraction
"""

import scrapy
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class GenericSpider(scrapy.Spider):
    """
    Generic spider that can scrape any website based on provided selectors
    """
    
    name = "generic"
    
    def __init__(self, job_id: str, start_url: str, selectors: Dict[str, str] = None,
                 config: Dict[str, Any] = None, *args, **kwargs):
        """
        Initialize spider with job configuration
        
        Args:
            job_id: Job identifier
            start_url: URL to start scraping
            selectors: CSS selectors for data extraction
            config: Additional configuration options
        """
        super().__init__(*args, **kwargs)
        
        self.job_id = job_id
        self.start_urls = [start_url]
        self.selectors = selectors or {}
        self.config = config or {}
        
        self.items_scraped = 0
        self.items_failed = 0
        
        logger.info(f"Initialized GenericSpider for job {job_id}")
        logger.info(f"Target URL: {start_url}")
        logger.info(f"Selectors: {selectors}")
    
    def parse(self, response):
        """
        Parse the response and extract data using configured selectors
        
        Args:
            response: Scrapy response object
        """
        logger.info(f"Parsing: {response.url}")
        
        try:
            # Extract data using selectors
            item = {
                "job_id": self.job_id,
                "url": response.url,
                "data": {}
            }
            
            # If selectors are provided, use them
            if self.selectors:
                for field_name, selector in self.selectors.items():
                    item["data"][field_name] = self._extract_field(response, selector)
            
            else:
                # No selectors - use ML-based extraction (if enabled)
                item["data"] = self._ml_extract(response)
            
            self.items_scraped += 1
            yield item
            
            # Follow links if configured
            if self.config.get("follow_links", False):
                max_pages = self.config.get("max_pages", 10)
                if self.items_scraped < max_pages:
                    # Extract and follow links
                    for link in response.css("a::attr(href)").getall():
                        if link:
                            yield response.follow(link, callback=self.parse)
            
        except Exception as e:
            logger.error(f"Error parsing {response.url}: {e}", exc_info=True)
            self.items_failed += 1
    
    def _extract_field(self, response, selector: str) -> Any:
        """
        Extract a field using CSS or XPath selector
        
        Args:
            response: Scrapy response
            selector: CSS or XPath selector string
            
        Returns:
            Extracted data
        """
        try:
            # Check if it's an XPath selector
            if selector.startswith("//"):
                result = response.xpath(selector).getall()
            else:
                # CSS selector
                result = response.css(selector).getall()
            
            # Return first item if single result, otherwise list
            if len(result) == 1:
                return result[0].strip()
            elif len(result) > 1:
                return [r.strip() for r in result]
            else:
                return None
                
        except Exception as e:
            logger.warning(f"Failed to extract with selector '{selector}': {e}")
            return None
    
    def _ml_extract(self, response) -> Dict[str, Any]:
        """
        Use ML-based extraction when no selectors are provided
        
        Args:
            response: Scrapy response
            
        Returns:
            Extracted data dictionary
        """
        try:
            from ml.extractors.smart_selector import SmartExtractor
            
            extractor = SmartExtractor()
            return extractor.extract(response.text, response.url)
            
        except Exception as e:
            logger.warning(f"ML extraction failed: {e}")
            # Fallback to basic extraction
            return {
                "title": response.css("title::text").get(),
                "headings": response.css("h1::text, h2::text").getall()[:5],
                "text": " ".join(response.css("p::text").getall()[:3])
            }
    
    def closed(self, reason):
        """Called when spider closes"""
        logger.info(f"Spider closed: {reason}")
        logger.info(f"Items scraped: {self.items_scraped}")
        logger.info(f"Items failed: {self.items_failed}")
