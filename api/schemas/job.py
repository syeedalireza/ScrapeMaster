"""
Job schemas for request/response validation
"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum


class JobEngine(str, Enum):
    """Available scraping engines"""
    AUTO = "auto"
    SCRAPY = "scrapy"
    PLAYWRIGHT = "playwright"


class JobPriority(str, Enum):
    """Job priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"


class JobStatus(str, Enum):
    """Job status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobCreate(BaseModel):
    """Schema for creating a new job"""
    url: str = Field(..., description="Target URL to scrape")
    engine: JobEngine = Field(JobEngine.AUTO, description="Scraping engine to use")
    priority: JobPriority = Field(JobPriority.NORMAL, description="Job priority")
    selectors: Optional[Dict[str, str]] = Field(None, description="CSS selectors for data extraction")
    config: Optional[Dict[str, Any]] = Field(None, description="Additional configuration")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "url": "https://example.com/products",
                "engine": "auto",
                "priority": "normal",
                "selectors": {
                    "title": "h1.product-title",
                    "price": "span.price::text",
                    "description": "div.description"
                },
                "config": {
                    "max_pages": 10,
                    "follow_links": True
                }
            }
        }
    }


class JobUpdate(BaseModel):
    """Schema for updating a job"""
    status: Optional[JobStatus] = None
    progress: Optional[float] = Field(None, ge=0.0, le=100.0)
    items_scraped: Optional[int] = Field(None, ge=0)
    items_failed: Optional[int] = Field(None, ge=0)
    error_message: Optional[str] = None


class JobResponse(BaseModel):
    """Schema for job response"""
    id: str
    user_id: Optional[str]
    url: str
    engine: str
    priority: str
    selectors: Optional[Dict[str, str]]
    config: Optional[Dict[str, Any]]
    status: str
    progress: float
    items_scraped: int
    items_failed: int
    error_message: Optional[str]
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    updated_at: Optional[datetime]
    metadata: Optional[Dict[str, Any]]
    
    model_config = {
        "from_attributes": True
    }
