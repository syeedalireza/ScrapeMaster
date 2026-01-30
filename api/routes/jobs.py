"""
Job management routes
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List, Optional
from datetime import datetime

from api.core.database import get_postgres_session
from api.core.security import get_current_user
from api.models.job import Job, JobStatus
from api.schemas.job import JobCreate, JobResponse, JobUpdate
from scrapers.tasks import dispatch_scraping_job

router = APIRouter()


@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_data: JobCreate,
    db: AsyncSession = Depends(get_postgres_session),
    current_user: dict = Depends(get_current_user)
):
    """Create a new scraping job"""
    
    # Create job in database
    job = Job(
        user_id=current_user["user_id"],
        url=job_data.url,
        engine=job_data.engine.value,
        priority=job_data.priority,
        selectors=job_data.selectors,
        config=job_data.config,
        status=JobStatus.PENDING
    )
    
    db.add(job)
    await db.commit()
    await db.refresh(job)
    
    # Dispatch to Celery worker
    try:
        dispatch_scraping_job.delay(job.id)
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error_message = f"Failed to dispatch job: {str(e)}"
        await db.commit()
    
    return job


@router.get("/", response_model=List[JobResponse])
async def list_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    status: Optional[JobStatus] = None,
    db: AsyncSession = Depends(get_postgres_session),
    current_user: dict = Depends(get_current_user)
):
    """List all jobs for current user"""
    
    query = select(Job).where(Job.user_id == current_user["user_id"])
    
    if status:
        query = query.where(Job.status == status)
    
    query = query.order_by(desc(Job.created_at)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    jobs = result.scalars().all()
    
    return jobs


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    db: AsyncSession = Depends(get_postgres_session),
    current_user: dict = Depends(get_current_user)
):
    """Get job details by ID"""
    
    result = await db.execute(
        select(Job).where(
            Job.id == job_id,
            Job.user_id == current_user["user_id"]
        )
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    return job


@router.patch("/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: str,
    job_update: JobUpdate,
    db: AsyncSession = Depends(get_postgres_session),
    current_user: dict = Depends(get_current_user)
):
    """Update job status and progress"""
    
    result = await db.execute(
        select(Job).where(
            Job.id == job_id,
            Job.user_id == current_user["user_id"]
        )
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Update fields
    update_data = job_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(job, field, value)
    
    if job_update.status == JobStatus.RUNNING and not job.started_at:
        job.started_at = datetime.utcnow()
    elif job_update.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
        job.completed_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(job)
    
    return job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_job(
    job_id: str,
    db: AsyncSession = Depends(get_postgres_session),
    current_user: dict = Depends(get_current_user)
):
    """Cancel a running job"""
    
    result = await db.execute(
        select(Job).where(
            Job.id == job_id,
            Job.user_id == current_user["user_id"]
        )
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel completed job"
        )
    
    job.status = JobStatus.CANCELLED
    job.completed_at = datetime.utcnow()
    
    await db.commit()
    
    return None
