from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from pydantic import BaseModel

class ReportRequest(BaseModel):
    project_id: int
    report_type: str  # test_summary, detailed_analysis, comparison, monitoring
    test_run_ids: Optional[List[int]] = None
    date_range: Optional[Tuple[datetime, datetime]] = None
    format: str = "html"  # html, pdf, json

class ReportResponse(BaseModel):
    report_id: str
    report_type: str
    format: str
    file_path: str
    download_url: str
    generated_at: datetime
    status: str
