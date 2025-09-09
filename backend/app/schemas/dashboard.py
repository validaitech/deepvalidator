from pydantic import BaseModel
from typing import List, Optional, Union

class MetricsPoint(BaseModel):
    date: str   # must be a string for XAxis
    pass_rate: float
    latency: float

class RecentRun(BaseModel):
    id: Union[int, str]
    project_id: str
    status: str
    pass_rate: float
    started_at: str

class DashboardStats(BaseModel):
    total_projects: int
    total_test_runs: int
    average_pass_rate: float
    average_latency: float
    recent_activity: List[RecentRun]
    metrics_over_time: List[MetricsPoint]
