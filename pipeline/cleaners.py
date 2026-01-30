"""
Data cleaning and normalization
"""

import logging
import re
from typing import Any, Dict
import html

logger = logging.getLogger(__name__)


class DataCleaner:
    """
    Cleans and normalizes scraped data
    """
    
    def __init__(self):
        self.stats = {
            "items_cleaned": 0,
            "fields_cleaned": 0
        }
    
    def clean(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Clean a single item
        
        Args:
            item: Item to clean
            
        Returns:
            Cleaned item
        """
        if "data" in item and isinstance(item["data"], dict):
            item["data"] = self._clean_dict(item["data"])
            self.stats["items_cleaned"] += 1
        
        return item
    
    def _clean_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively clean dictionary values"""
        cleaned = {}
        
        for key, value in data.items():
            if isinstance(value, str):
                cleaned[key] = self._clean_string(value)
                self.stats["fields_cleaned"] += 1
            elif isinstance(value, list):
                cleaned[key] = [
                    self._clean_string(v) if isinstance(v, str) else v
                    for v in value
                ]
            elif isinstance(value, dict):
                cleaned[key] = self._clean_dict(value)
            else:
                cleaned[key] = value
        
        return cleaned
    
    def _clean_string(self, text: str) -> str:
        """
        Clean a string value
        
        Args:
            text: Text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Decode HTML entities
        text = html.unescape(text)
        
        # Remove HTML tags if any leaked through
        text = re.sub(r'<[^>]+>', '', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove zero-width characters
        text = re.sub(r'[\u200b\u200c\u200d\ufeff]', '', text)
        
        # Trim
        text = text.strip()
        
        return text
    
    def normalize_price(self, price_str: str) -> Optional[float]:
        """
        Normalize price string to float
        
        Args:
            price_str: Price string (e.g., "$1,234.56")
            
        Returns:
            Float value or None
        """
        try:
            # Remove currency symbols and commas
            cleaned = re.sub(r'[^\d.]', '', price_str)
            return float(cleaned)
        except:
            return None
    
    def normalize_date(self, date_str: str) -> Optional[str]:
        """
        Normalize date string to ISO format
        
        Args:
            date_str: Date string
            
        Returns:
            ISO formatted date or None
        """
        from dateutil import parser
        
        try:
            dt = parser.parse(date_str)
            return dt.isoformat()
        except:
            return None
    
    def get_stats(self) -> Dict[str, int]:
        """Get cleaning statistics"""
        return self.stats
