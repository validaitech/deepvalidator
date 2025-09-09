from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.core.database import get_db
from app.orchestrator.test_runner import TestRunner
from app.schemas.testing import TestConfigRequest, TestRunResponse
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)

# -------------------------
# New: In-memory fallback store (replace with DB queries)
# -------------------------
_test_runs: List[Dict[str, Any]] = []


# -------------------------
# New Test Endpoint (used by Dashboard modal)
# -------------------------
@router.post("/tests")
async def create_test(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new test run (minimal, triggered from Dashboard modal).
    """
    try:
        new_id = len(_test_runs) + 1
        new_test = {
            "id": new_id,
            "project_id": payload.get("project", "Unknown Project"),
            "status": "running",
            "pass_rate": 0.0,
            "started_at": datetime.utcnow().isoformat(),
        }
        _test_runs.append(new_test)

        logger.info(f"Created new test run {new_id} for project {new_test['project_id']}")
        return new_test

    except Exception as e:
        logger.error(f"Failed to create test run: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create test run",
        )


# -------------------------
# New Dashboard Stats Endpoint
# -------------------------
@router.get("/monitoring/dashboard/stats")
async def get_dashboard_stats():
    """
    Aggregate stats for Dashboard view.
    """
    try:
        total_runs = len(_test_runs)
        total_projects = len({t["project_id"] for t in _test_runs}) if _test_runs else 0
        avg_pass_rate = (
            sum(t["pass_rate"] for t in _test_runs) / total_runs if total_runs else 0
        )

        # Fake latency for now
        avg_latency = 1.2

        metrics_over_time = [
            {"date": "Sept 1", "pass_rate": 0.9, "latency": 1.4},
            {"date": "Sept 2", "pass_rate": 0.88, "latency": 1.2},
            {"date": "Sept 3", "pass_rate": 0.95, "latency": 1.8},
        ]

        return {
            "total_projects": total_projects,
            "total_test_runs": total_runs,
            "average_pass_rate": avg_pass_rate,
            "average_latency": avg_latency,
            "recent_activity": _test_runs[-5:],  # last 5 runs
            "metrics_over_time": metrics_over_time,
        }

    except Exception as e:
        logger.error(f"Failed to get dashboard stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve dashboard stats",
        )


# -------------------------
# Existing Endpoints
# -------------------------
@router.post("/run", response_model=TestRunResponse)
async def run_tests(
    config: TestConfigRequest,
    db: AsyncSession = Depends(get_db),
):
    """Run a test suite based on configuration"""
    try:
        runner = TestRunner(db)
        test_run = await runner.run_test_suite(
            project_id=config.project_id,
            test_config=config.config,
            test_type=config.test_type,
        )

        logger.info(f"Started test run {test_run.id} for project {config.project_id}")

        return TestRunResponse(
            run_id=test_run.id,
            project_id=config.project_id,
            status=test_run.status,
            started_at=test_run.started_at,
            message="Test run started successfully",
        )

    except Exception as e:
        logger.error(f"Failed to start test run: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start test run: {str(e)}",
        )


@router.get("/runs/{run_id}", response_model=TestRunResponse)
async def get_test_run(
    run_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get test run status and results"""
    try:
        runner = TestRunner(db)
        test_run = await runner.get_test_run(run_id)

        if not test_run:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Test run not found",
            )

        return TestRunResponse(
            run_id=test_run.id,
            project_id=test_run.project_id,
            status=test_run.status,
            started_at=test_run.started_at,
            completed_at=test_run.completed_at,
            results=test_run.results,
            metrics=test_run.metrics,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get test run {run_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve test run",
        )


@router.get("/runs/{run_id}/results")
async def get_test_results(
    run_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get detailed test results for a run"""
    try:
        runner = TestRunner(db)
        results = await runner.get_test_results(run_id)

        return {
            "run_id": run_id,
            "results": results,
            "total_tests": len(results),
            "passed": len([r for r in results if r["status"] == "passed"]),
            "failed": len([r for r in results if r["status"] == "failed"]),
        }

    except Exception as e:
        logger.error(f"Failed to get test results for run {run_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve test results",
        )


@router.post("/configs/validate")
async def validate_test_config(
    config: Dict[str, Any],
    db: AsyncSession = Depends(get_db),
):
    """Validate test configuration before running"""
    try:
        runner = TestRunner(db)
        validation_result = await runner.validate_config(config)

        return {
            "valid": validation_result["valid"],
            "errors": validation_result.get("errors", []),
            "warnings": validation_result.get("warnings", []),
        }

    except Exception as e:
        logger.error(f"Config validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Config validation failed",
        )


@router.post("/configs/upload")
async def upload_test_config(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload test configuration file (YAML/JSON)"""
    try:
        if file.content_type not in [
            "application/json",
            "application/x-yaml",
            "text/yaml",
        ]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only JSON and YAML files are supported",
            )

        content = await file.read()
        runner = TestRunner(db)

        config = await runner.parse_config_file(content, file.filename)
        validation_result = await runner.validate_config(config)

        return {
            "filename": file.filename,
            "config": config,
            "validation": validation_result,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Config upload failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Config upload failed",
        )


@router.get("/templates")
async def get_test_templates():
    """Get test configuration templates"""
    templates = {
        "rag_validation": {
            "name": "RAG Validation Template",
            "description": "Template for validating RAG applications",
            "config": {
                "test_type": "rag",
                "tests": [
                    {
                        "name": "retrieval_relevance",
                        "query": "What is machine learning?",
                        "expected_context": "Machine learning is a subset of AI...",
                        "metrics": ["precision", "recall", "f1_score"],
                    }
                ],
            },
        },
        "summarization": {
            "name": "Summarization Template",
            "description": "Template for summarization model testing",
            "config": {
                "test_type": "summarization",
                "tests": [
                    {
                        "name": "faithfulness_check",
                        "original_text": "Long document text...",
                        "summary": "Short summary...",
                        "metrics": ["faithfulness", "coverage", "rouge"],
                    }
                ],
            },
        },
        "multi_agent": {
            "name": "Multi-Agent Template",
            "description": "Template for multi-agent workflow testing",
            "config": {
                "test_type": "multi_agent",
                "agents": [
                    {
                        "name": "research_agent",
                        "tools": ["web_search", "document_retrieval"],
                    }
                ],
                "workflow_tests": [
                    {
                        "name": "end_to_end_flow",
                        "input": "Research the latest AI trends",
                        "expected_output_type": "structured_report",
                    }
                ],
            },
        },
    }

    return {"templates": templates}


@router.delete("/runs/{run_id}")
async def cancel_test_run(
    run_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Cancel a running test"""
    try:
        runner = TestRunner(db)
        success = await runner.cancel_test_run(run_id)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Test run not found or cannot be cancelled",
            )

        return {"message": "Test run cancelled successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to cancel test run {run_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel test run",
        )
