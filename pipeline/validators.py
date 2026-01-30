"""
Data validation using Pydantic models
"""

import logging
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, validator
from datetime import datetime

logger = logging.getLogger(__name__)


class ScrapedItemSchema(BaseModel):
    """
    Schema for validating scraped items
    """
    job_id: str = Field(..., description="Job identifier")
    url: str = Field(..., description="Source URL")
    data: Dict[str, Any] = Field(default_factory=dict, description="Extracted data")
    scraped_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    @validator("url")
    def validate_url(cls, v):
        """Validate URL format"""
        if not v.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return v
    
    @validator("data")
    def validate_data_not_empty(cls, v):
        """Ensure data is not empty"""
        if not v:
            logger.warning("Empty data field")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "abc123",
                "url": "https://example.com",
                "data": {
                    "title": "Example Title",
                    "price": "$99.99"
                },
                "scraped_at": "2024-01-15T10:30:00",
                "metadata": {
                    "domain": "example.com"
                }
            }
        }


class DataValidator:
    """
    Validates scraped data against schemas
    """
    
    def __init__(self):
        self.validation_errors = []
    
    def validate(self, item: Dict[str, Any]) -> bool:
        """
        Validate an item against the schema
        
        Args:
            item: Item to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            ScrapedItemSchema(**item)
            return True
        except Exception as e:
            logger.error(f"Validation error: {e}")
            self.validation_errors.append(str(e))
            return False
    
    def validate_batch(self, items: list) -> tuple:
        """
        Validate a batch of items
        
        Args:
            items: List of items to validate
            
        Returns:
            Tuple of (valid_items, invalid_items)
        """
        valid = []
        invalid = []
        
        for item in items:
            if self.validate(item):
                valid.append(item)
            else:
                invalid.append(item)
        
        logger.info(f"Validated {len(valid)} valid, {len(invalid)} invalid items")
        
        return valid, invalid
    
    def get_errors(self) -> list:
        """Get all validation errors"""
        return self.validation_errors
