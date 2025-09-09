from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.reports.generator import ReportGenerator
from app.schemas.reports import ReportRequest, ReportResponse
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)

@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    request: ReportRequest,
    db: AsyncSession = Depends(get_db)
):
    """Generate a test report"""
    try:
        generator = ReportGenerator(db)
        
        # Generate report based on type
        report_data = await generator.generate_report(
            report_type=request.report_type,
            project_id=request.project_id,
            test_run_ids=request.test_run_ids,
            date_range=request.date_range,
            format=request.format
        )
        
        logger.info(f"Generated {request.report_type} report for project {request.project_id}")
        
        return ReportResponse(
            report_id=report_data["report_id"],
            report_type=request.report_type,
            format=request.format,
            file_path=report_data["file_path"],
            download_url=f"/api/v1/reports/{report_data['report_id']}/download",
            generated_at=report_data["generated_at"],
            status="completed"
        )
        
    except Exception as e:
        logger.error(f"Report generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}"
        )

@router.get("/{report_id}")
async def get_report(
    report_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get report information"""
    try:
        generator = ReportGenerator(db)
        report_info = await generator.get_report_info(report_id)
        
        if not report_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found"
            )
        
        return report_info
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get report {report_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve report"
        )

@router.get("/{report_id}/download")
async def download_report(
    report_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Download report file"""
    try:
        generator = ReportGenerator(db)
        file_path = await generator.get_report_file_path(report_id)
        
        if not file_path or not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report file not found"
            )
        
        # Determine content type based on file extension
        content_type = "application/octet-stream"
        if file_path.suffix == ".pdf":
            content_type = "application/pdf"
        elif file_path.suffix == ".html":
            content_type = "text/html"
        elif file_path.suffix == ".json":
            content_type = "application/json"
        
        return FileResponse(
            path=file_path,
            media_type=content_type,
            filename=file_path.name
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to download report {report_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to download report"
        )

@router.get("/")
async def list_reports(
    project_id: Optional[int] = None,
    report_type: Optional[str] = None,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """List generated reports"""
    try:
        generator = ReportGenerator(db)
        reports = await generator.list_reports(
            project_id=project_id,
            report_type=report_type,
            limit=limit
        )
        
        return {
            "reports": reports,
            "total": len(reports)
        }
        
    except Exception as e:
        logger.error(f"Failed to list reports: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve reports"
        )

@router.delete("/{report_id}")
async def delete_report(
    report_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Delete a report"""
    try:
        generator = ReportGenerator(db)
        success = await generator.delete_report(report_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found"
            )
        
        logger.info(f"Deleted report {report_id}")
        return {"message": "Report deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete report {report_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete report"
        )

@router.get("/templates/")
async def get_report_templates():
    """Get available report templates"""
    templates = {
        "test_summary": {
            "name": "Test Summary Report",
            "description": "Summary of test runs with pass/fail rates",
            "formats": ["html", "pdf", "json"]
        },
        "detailed_analysis": {
            "name": "Detailed Analysis Report",
            "description": "Comprehensive analysis with metrics and charts",
            "formats": ["html", "pdf"]
        },
        "comparison": {
            "name": "Comparison Report",
            "description": "Compare results across multiple test runs",
            "formats": ["html", "pdf", "json"]
        },
        "monitoring": {
            "name": "Monitoring Report",
            "description": "System performance and health metrics",
            "formats": ["html", "pdf"]
        }
    }
    
    return {"templates": templates}
