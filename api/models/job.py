"""
Job model for PostgreSQL
"""

from sqlalchemy import Column, String, Integer, DateTime, JSON, Enum as SQLEnum, Float
from sqlalchemy.sql import func
from datetime import datetime
import enum
import uuid

from api.core.database import Base


class JobStatus(str, enum.Enum):
    """Job status enumeration"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobPriority(str, enum.Enum):
    """Job priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"


class Job(Base):
    """Scraping job model"""
    
    __tablename__ = "jobs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=True)
    
    # Job Configuration
    url = Column(String, nullable=False)
    engine = Column(String, default="auto")  # auto, scrapy, playwright
    priority = Column(SQLEnum(JobPriority), default=JobPriority.NORMAL)
    
    # Scraping Configuration
    selectors = Column(JSON, nullable=True)
    config = Column(JSON, nullable=True)
    
    # Status
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING)
    progress = Column(Float, default=0.0)
    
    # Results
    items_scraped = Column(Integer, default=0)
    items_failed = Column(Integer, default=0)
    error_message = Column(String, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Metadata
    metadata = Column(JSON, nullable=True)
    
    def __repr__(self):
        return f"<Job {self.id} - {self.status}>"
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "url": self.url,
            "engine": self.engine,
            "priority": self.priority.value if self.priority else None,
            "selectors": self.selectors,
            "config": self.config,
            "status": self.status.value if self.status else None,
            "progress": self.progress,
            "items_scraped": self.items_scraped,
            "items_failed": self.items_failed,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "metadata": self.metadata
        }
