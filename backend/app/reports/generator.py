from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger

logger = get_logger(__name__)

REPORTS_DIR = Path("app/reports/generated")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

class ReportGenerator:
    """Generate HTML/JSON reports and manage them"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_report(self, report_type: str, project_id: int, test_run_ids: Optional[List[int]], date_range: Optional[List[str]], format: str = "html") -> Dict[str, Any]:
        report_id = f"rep_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        generated_at = datetime.utcnow().isoformat()

        # Create simple content
        content = {
            "report_id": report_id,
            "type": report_type,
            "project_id": project_id,
            "test_run_ids": test_run_ids or [],
            "generated_at": generated_at,
            "summary": {
                "note": "Sample report content. Integrate real aggregation later.",
            }
        }

        if format == "json":
            file_path = REPORTS_DIR / f"{report_id}.json"
            file_path.write_text(json.dumps(content, indent=2), encoding="utf-8")
        else:
            file_path = REPORTS_DIR / f"{report_id}.html"
            html = f"""
            <!DOCTYPE html>
            <html><head><meta charset='utf-8'><title>DeepValidator Report</title>
            <style>body{{font-family:Arial;margin:2rem;}} .hdr{{font-size:20px;font-weight:bold}}</style>
            </head><body>
            <div class='hdr'>DeepValidator Report - {report_type}</div>
            <p>Project: {project_id}</p>
            <p>Generated at: {generated_at}</p>
            <pre>{json.dumps(content, indent=2)}</pre>
            </body></html>
            """
            file_path.write_text(html, encoding="utf-8")

        return {
            "report_id": report_id,
            "file_path": str(file_path),
            "generated_at": generated_at,
        }

    async def get_report_info(self, report_id: str) -> Optional[Dict[str, Any]]:
        for ext in (".html", ".json"):
            p = REPORTS_DIR / f"{report_id}{ext}"
            if p.exists():
                return {
                    "report_id": report_id,
                    "file_path": str(p),
                    "size": p.stat().st_size,
                    "modified": datetime.fromtimestamp(p.stat().st_mtime).isoformat(),
                }
        return None

    async def get_report_file_path(self, report_id: str) -> Optional[Path]:
        for ext in (".html", ".json"):
            p = REPORTS_DIR / f"{report_id}{ext}"
            if p.exists():
                return p
        return None

    async def list_reports(self, project_id: Optional[int], report_type: Optional[str], limit: int = 20) -> List[Dict[str, Any]]:
        items = []
        for p in sorted(REPORTS_DIR.glob("rep_*.*"), key=lambda x: x.stat().st_mtime, reverse=True)[:limit]:
            items.append({
                "report_id": p.stem,
                "file_path": str(p),
                "size": p.stat().st_size,
                "modified": datetime.fromtimestamp(p.stat().st_mtime).isoformat(),
            })
        return items

    async def delete_report(self, report_id: str) -> bool:
        fp = await self.get_report_file_path(report_id)
        if fp and fp.exists():
            fp.unlink(missing_ok=True)
            return True
        return False

