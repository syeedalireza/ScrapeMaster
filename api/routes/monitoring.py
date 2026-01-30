"""
Monitoring and statistics routes
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta
from typing import Dict, Any

from api.core.database import get_postgres_session, get_mongo_db, get_redis
from api.core.security import get_current_user
from api.models.job import Job, JobStatus

router = APIRouter()


@router.get("/stats")
async def get_statistics(
    db: AsyncSession = Depends(get_postgres_session),
    current_user: dict = Depends(get_current_user)
):
    """Get overall statistics for user's jobs"""
    
    user_id = current_user["user_id"]
    
    # Total jobs by status
    status_counts = {}
    for status in JobStatus:
        result = await db.execute(
            select(func.count(Job.id)).where(
                Job.user_id == user_id,
                Job.status == status
            )
        )
        status_counts[status.value] = result.scalar()
    
    # Total items scraped
    result = await db.execute(
        select(func.sum(Job.items_scraped)).where(Job.user_id == user_id)
    )
    total_items = result.scalar() or 0
    
    # Jobs in last 24 hours
    yesterday = datetime.utcnow() - timedelta(days=1)
    result = await db.execute(
        select(func.count(Job.id)).where(
            Job.user_id == user_id,
            Job.created_at >= yesterday
        )
    )
    jobs_last_24h = result.scalar()
    
    # Success rate
    completed_result = await db.execute(
        select(func.count(Job.id)).where(
            Job.user_id == user_id,
            Job.status == JobStatus.COMPLETED
        )
    )
    completed = completed_result.scalar()
    
    failed_result = await db.execute(
        select(func.count(Job.id)).where(
            Job.user_id == user_id,
            Job.status == JobStatus.FAILED
        )
    )
    failed = failed_result.scalar()
    
    total_finished = completed + failed
    success_rate = (completed / total_finished * 100) if total_finished > 0 else 0
    
    return {
        "status_counts": status_counts,
        "total_items_scraped": int(total_items),
        "jobs_last_24h": jobs_last_24h,
        "success_rate": round(success_rate, 2),
        "total_jobs": sum(status_counts.values())
    }


@router.get("/proxies")
async def get_proxy_health():
    """Get proxy pool health statistics"""
    
    mongo_db = get_mongo_db()
    
    # Get proxy statistics from MongoDB
    pipeline = [
        {
            "$group": {
                "_id": "$status",
                "count": {"$sum": 1},
                "avg_success_rate": {"$avg": "$success_rate"}
            }
        }
    ]
    
    cursor = mongo_db.proxy_health.aggregate(pipeline)
    stats = {}
    async for doc in cursor:
        stats[doc["_id"]] = {
            "count": doc["count"],
            "avg_success_rate": round(doc.get("avg_success_rate", 0) * 100, 2)
        }
    
    # Total proxies
    total = await mongo_db.proxy_health.count_documents({})
    
    return {
        "total_proxies": total,
        "by_status": stats
    }


@router.get("/workers")
async def get_worker_status():
    """Get Celery worker status"""
    
    redis = get_redis()
    
    # Get worker information from Redis
    # This is a placeholder - actual implementation would use Celery inspect
    
    return {
        "scrapy_workers": {
            "active": 2,
            "total": 2
        },
        "playwright_workers": {
            "active": 1,
            "total": 1
        },
        "queue_length": 0
    }


@router.get("/system")
async def get_system_metrics():
    """Get system health metrics"""
    
    redis = get_redis()
    
    # Redis health
    try:
        redis_healthy = await redis.ping()
    except:
        redis_healthy = False
    
    # MongoDB health
    mongo_db = get_mongo_db()
    try:
        await mongo_db.command("ping")
        mongo_healthy = True
    except:
        mongo_healthy = False
    
    return {
        "redis": "healthy" if redis_healthy else "unhealthy",
        "mongodb": "healthy" if mongo_healthy else "unhealthy",
        "api": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }
