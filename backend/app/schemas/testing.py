from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel

class TestConfigRequest(BaseModel):
    project_id: int
    test_type: str  # rag, summarization, multi_agent, data_validation
    config: Dict[str, Any]

class TestRunResponse(BaseModel):
    run_id: int
    project_id: int
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    results: Optional[Dict[str, Any]] = None
    metrics: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

class TestResultResponse(BaseModel):
    result_id: int
    test_run_id: int
    test_name: str
    status: str
    passed: bool
    metrics: Dict[str, Any]
    execution_time: float
    created_at: datetime
