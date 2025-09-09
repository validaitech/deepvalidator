from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from app.schemas.dashboard import DashboardStats, RecentRun, MetricsPoint
from app.core.database import get_db
from app.monitor.metrics_collector import MetricsCollector
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    # Example data — replace with DB queries later
    return DashboardStats(
        total_projects=12,
        total_test_runs=248,
        average_pass_rate=0.92,
        average_latency=1.2,
        recent_activity=[
            RecentRun(
                id=238,
                project_id="RAG Validator",
                status="completed",
                pass_rate=0.95,
                started_at=datetime(2025, 9, 7, 12, 34, 56).isoformat()
            ),
            RecentRun(
                id=237,
                project_id="Summarizer Agent",
                status="failed",
                pass_rate=0.72,
                started_at=datetime(2025, 9, 6, 18, 15, 0).isoformat()
            ),
        ],
        metrics_over_time=[
            MetricsPoint(date="Sept 1", pass_rate=0.90, latency=1.4),
            MetricsPoint(date="Sept 2", pass_rate=0.88, latency=1.2),
            MetricsPoint(date="Sept 3", pass_rate=0.95, latency=1.8),
            MetricsPoint(date="Sept 4", pass_rate=0.86, latency=1.6),
        ]
    )


@router.get("/metrics")
async def get_metrics(
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    metric_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get system metrics"""
    try:
        collector = MetricsCollector()
        
        # Set default time range if not provided
        if not start_time:
            start_time = datetime.utcnow() - timedelta(hours=24)
        if not end_time:
            end_time = datetime.utcnow()
        
        metrics = await collector.get_metrics(
            start_time=start_time,
            end_time=end_time,
            metric_type=metric_type
        )
        
        return {
            "metrics": metrics,
            "time_range": {
                "start": start_time.isoformat(),
                "end": end_time.isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get metrics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve metrics"
        )

@router.get("/health")
async def get_system_health(db: AsyncSession = Depends(get_db)):
    """Get system health status"""
    try:
        collector = MetricsCollector()
        health_status = await collector.get_system_health()
        
        return {
            "status": health_status["overall_status"],
            "services": health_status["services"],
            "uptime": health_status["uptime"],
            "last_check": health_status["last_check"]
        }
        
    except Exception as e:
        logger.error(f"Failed to get health status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve health status"
        )

@router.get("/alerts")
async def get_alerts(
    active_only: bool = True,
    severity: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get system alerts"""
    try:
        collector = MetricsCollector()
        alerts = await collector.get_alerts(
            active_only=active_only,
            severity=severity
        )
        
        return {
            "alerts": alerts,
            "total_count": len(alerts),
            "active_count": len([a for a in alerts if a["status"] == "active"])
        }
        
    except Exception as e:
        logger.error(f"Failed to get alerts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve alerts"
        )

@router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Acknowledge an alert"""
    try:
        collector = MetricsCollector()
        success = await collector.acknowledge_alert(alert_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Alert not found"
            )
        
        return {"message": "Alert acknowledged successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to acknowledge alert {alert_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to acknowledge alert"
        )

@router.get("/dashboard/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """Get dashboard statistics"""
    try:
        collector = MetricsCollector()
        stats = await collector.get_dashboard_stats()
        
        return {
            "total_projects": stats["total_projects"],
            "total_test_runs": stats["total_test_runs"],
            "average_pass_rate": stats["average_pass_rate"],
            "average_latency": stats["average_latency"],
            "recent_activity": stats["recent_activity"]
        }
        
    except Exception as e:
        logger.error(f"Failed to get dashboard stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve dashboard statistics"
        )

@router.get("/performance")
async def get_performance_metrics(
    time_range: str = "24h",
    db: AsyncSession = Depends(get_db)
):
    """Get performance metrics"""
    try:
        collector = MetricsCollector()
        
        # Parse time range
        if time_range == "1h":
            start_time = datetime.utcnow() - timedelta(hours=1)
        elif time_range == "24h":
            start_time = datetime.utcnow() - timedelta(days=1)
        elif time_range == "7d":
            start_time = datetime.utcnow() - timedelta(days=7)
        else:
            start_time = datetime.utcnow() - timedelta(days=1)
        
        metrics = await collector.get_performance_metrics(start_time)
        
        return {
            "time_range": time_range,
            "metrics": metrics,
            "summary": {
                "avg_response_time": metrics.get("avg_response_time", 0),
                "total_requests": metrics.get("total_requests", 0),
                "error_rate": metrics.get("error_rate", 0)
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get performance metrics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve performance metrics"
        )

@router.post("/events")
async def log_custom_event(
    event_type: str,
    event_data: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """Log custom monitoring event"""
    try:
        collector = MetricsCollector()
        event_id = await collector.log_event(event_type, event_data)
        
        return {
            "event_id": event_id,
            "message": "Event logged successfully"
        }
        
    except Exception as e:
        logger.error(f"Failed to log event: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to log event"
        )
