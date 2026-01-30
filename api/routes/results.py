"""
Results retrieval routes
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict, Any
from datetime import datetime

from api.core.database import get_postgres_session, get_mongo_db
from api.core.security import get_current_user
from api.models.job import Job

router = APIRouter()


@router.get("/{job_id}")
async def get_job_results(
    job_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_postgres_session),
    current_user: dict = Depends(get_current_user)
):
    """Get scraped data for a specific job"""
    
    # Verify job exists and belongs to user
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
    
    # Get scraped data from MongoDB
    mongo_db = get_mongo_db()
    cursor = mongo_db.scraped_data.find(
        {"job_id": job_id}
    ).skip(skip).limit(limit)
    
    results = []
    async for document in cursor:
        document["_id"] = str(document["_id"])
        if "scraped_at" in document:
            document["scraped_at"] = document["scraped_at"].isoformat()
        results.append(document)
    
    total = await mongo_db.scraped_data.count_documents({"job_id": job_id})
    
    return {
        "job_id": job_id,
        "total": total,
        "skip": skip,
        "limit": limit,
        "results": results
    }


@router.get("/{job_id}/export")
async def export_results(
    job_id: str,
    format: str = Query("json", regex="^(json|csv)$"),
    db: AsyncSession = Depends(get_postgres_session),
    current_user: dict = Depends(get_current_user)
):
    """Export job results in specified format"""
    
    # Verify job ownership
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
    
    # Get all results from MongoDB
    mongo_db = get_mongo_db()
    cursor = mongo_db.scraped_data.find({"job_id": job_id})
    
    results = []
    async for document in cursor:
        document.pop("_id", None)
        if "scraped_at" in document:
            document["scraped_at"] = document["scraped_at"].isoformat()
        results.append(document)
    
    if format == "csv":
        # Convert to CSV format
        import csv
        import io
        from fastapi.responses import StreamingResponse
        
        if not results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No results found"
            )
        
        output = io.StringIO()
        if results:
            # Flatten nested data for CSV
            flattened = []
            for r in results:
                flat = {"job_id": r.get("job_id"), "url": r.get("url")}
                if "data" in r:
                    for k, v in r["data"].items():
                        flat[k] = v
                flattened.append(flat)
            
            writer = csv.DictWriter(output, fieldnames=flattened[0].keys())
            writer.writeheader()
            writer.writerows(flattened)
        
        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=job_{job_id}.csv"}
        )
    
    # Default JSON format
    return {
        "job_id": job_id,
        "total": len(results),
        "results": results
    }


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job_results(
    job_id: str,
    db: AsyncSession = Depends(get_postgres_session),
    current_user: dict = Depends(get_current_user)
):
    """Delete all scraped data for a job"""
    
    # Verify job ownership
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
    
    # Delete from MongoDB
    mongo_db = get_mongo_db()
    await mongo_db.scraped_data.delete_many({"job_id": job_id})
    
    return None
