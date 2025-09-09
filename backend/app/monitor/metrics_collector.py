from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.project import Project
from app.models.test_run import TestRun

logger = get_logger(__name__)

class MetricsCollector:
    """Collects metrics for dashboard and monitoring APIs."""

    def __init__(self):
        pass

    async def get_metrics(self, start_time: datetime, end_time: datetime, metric_type: Optional[str] = None) -> Dict[str, Any]:
        # Placeholder: in production, query Prometheus or DB aggregations
        return {
            "requests_total": 1234,
            "avg_latency_ms": 120,
            "error_rate": 0.02,
            "from": start_time.isoformat(),
            "to": end_time.isoformat(),
        }

    async def get_system_health(self) -> Dict[str, Any]:
        # Placeholder health check
        return {
            "overall_status": "healthy",
            "services": {
                "api": "up",
                "db": "up",
                "redis": "up",
                "prometheus": "up",
            },
            "uptime": "72h",
            "last_check": datetime.utcnow().isoformat(),
        }

    async def get_alerts(self, active_only: bool = True, severity: Optional[str] = None) -> List[Dict[str, Any]]:
        # Placeholder alerts
        alerts = [
            {"id": "alrt_1", "status": "active", "severity": "warning", "message": "High latency detected"},
            {"id": "alrt_2", "status": "resolved", "severity": "critical", "message": "DB connection issue"},
        ]
        if active_only:
            alerts = [a for a in alerts if a["status"] == "active"]
        if severity:
            alerts = [a for a in alerts if a["severity"] == severity]
        return alerts

    async def acknowledge_alert(self, alert_id: str) -> bool:
        # Placeholder: pretend it worked
        return True

    async def get_dashboard_stats(self, db: Optional[AsyncSession] = None) -> Dict[str, Any]:
        stats = {
            "total_projects": 0,
            "total_test_runs": 0,
            "average_pass_rate": 0.0,
            "average_latency": 1.2,
            "recent_activity": [],
        }
        if not db:
            return stats
        # Count projects
        proj_count = await db.execute(select(func.count()).select_from(Project))
        stats["total_projects"] = proj_count.scalar() or 0

        # Test runs
        tr_count = await db.execute(select(func.count()).select_from(TestRun))
        stats["total_test_runs"] = tr_count.scalar() or 0

        # Average pass rate
        if stats["total_test_runs"]:
            pr = await db.execute(select(func.avg(TestRun.pass_rate)))
            stats["average_pass_rate"] = float(pr.scalar() or 0)

        # Recent activity
        recent = await db.execute(
            select(TestRun).order_by(TestRun.started_at.desc()).limit(5)
        )
        stats["recent_activity"] = [
            {
                "id": r.id,
                "project_id": r.project_id,
                "status": r.status,
                "pass_rate": r.pass_rate,
                "started_at": r.started_at.isoformat() if r.started_at else None
            }
            for r in recent.scalars().all()
        ]
        return stats

    async def get_performance_metrics(self, start_time: datetime) -> Dict[str, Any]:
        # Placeholder metrics
        return {
            "avg_response_time": 0.12,
            "total_requests": 10234,
            "error_rate": 0.015,
        }

    async def log_event(self, event_type: str, event_data: Dict[str, Any]) -> str:
        # Placeholder: return an ID
        return f"evt_{int(datetime.utcnow().timestamp())}"

