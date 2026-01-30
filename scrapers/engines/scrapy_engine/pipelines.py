"""
Scrapy item pipelines for data processing
"""

import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


class ValidationPipeline:
    """
    Validates scraped items before further processing
    """
    
    def process_item(self, item: Dict[str, Any], spider):
        """Validate item structure and required fields"""
        
        # Check required fields
        if "job_id" not in item:
            logger.error("Item missing job_id, dropping")
            raise DropItem("Missing job_id")
        
        if "url" not in item:
            logger.error("Item missing URL, dropping")
            raise DropItem("Missing URL")
        
        # Ensure data field exists
        if "data" not in item:
            item["data"] = {}
        
        return item


class CleaningPipeline:
    """
    Cleans and normalizes scraped data
    """
    
    def process_item(self, item: Dict[str, Any], spider):
        """Clean and normalize item data"""
        
        if "data" in item and isinstance(item["data"], dict):
            cleaned_data = {}
            
            for key, value in item["data"].items():
                # Clean string values
                if isinstance(value, str):
                    cleaned_data[key] = self._clean_string(value)
                elif isinstance(value, list):
                    cleaned_data[key] = [
                        self._clean_string(v) if isinstance(v, str) else v
                        for v in value
                    ]
                else:
                    cleaned_data[key] = value
            
            item["data"] = cleaned_data
        
        # Add timestamp
        item["scraped_at"] = datetime.utcnow()
        
        return item
    
    def _clean_string(self, text: str) -> str:
        """Clean a string value"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Remove common HTML entities
        text = text.replace("&nbsp;", " ")
        text = text.replace("&amp;", "&")
        text = text.replace("&lt;", "<")
        text = text.replace("&gt;", ">")
        text = text.replace("&quot;", '"')
        
        return text.strip()


class MongoDBPipeline:
    """
    Stores scraped items in MongoDB
    """
    
    def __init__(self):
        self.client = None
        self.db = None
        self.collection = None
    
    def open_spider(self, spider):
        """Initialize MongoDB connection when spider opens"""
        from pymongo import MongoClient
        from api.core.config import settings
        
        try:
            self.client = MongoClient(settings.mongo_url)
            self.db = self.client[settings.MONGO_DB]
            self.collection = self.db["scraped_data"]
            logger.info("Connected to MongoDB for storage")
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
    
    def close_spider(self, spider):
        """Close MongoDB connection when spider closes"""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")
    
    def process_item(self, item: Dict[str, Any], spider):
        """Store item in MongoDB"""
        
        if self.collection is not None:
            try:
                # Add metadata
                item["metadata"] = {
                    "spider": spider.name,
                    "domain": self._extract_domain(item.get("url", "")),
                    "scraped_at": item.get("scraped_at", datetime.utcnow())
                }
                
                # Insert into MongoDB
                result = self.collection.insert_one(item)
                logger.debug(f"Stored item with ID: {result.inserted_id}")
                
            except Exception as e:
                logger.error(f"Failed to store item in MongoDB: {e}")
        
        return item
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        from urllib.parse import urlparse
        try:
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return ""


class DropItem(Exception):
    """Exception to drop an item from the pipeline"""
    pass
