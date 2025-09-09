import json
import uuid
import time
from datetime import datetime
from typing import Dict, Any, List, Optional

import yaml
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.test_run import TestRun
from app.models.test_result import TestResult

logger = get_logger(__name__)

class TestRunner:
    """Test orchestration engine for running configurable test suites"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def run_test_suite(self, project_id: int, test_config: Dict[str, Any], test_type: str) -> TestRun:
        """Create a TestRun, execute tests, and persist results"""
        # Create TestRun
        test_run = TestRun(
            project_id=project_id,
            name=test_config.get("name", f"{test_type}_suite"),
            test_type=test_type,
            status="running",
            config=test_config,
            started_at=datetime.utcnow(),
        )
        self.db.add(test_run)
        await self.db.commit()
        await self.db.refresh(test_run)

        # Execute tests (simulate execution for now)
        tests = test_config.get("tests", [])
        passed = 0
        failed = 0
        results_payload: List[Dict[str, Any]] = []

        for t in tests:
            test_name = t.get("name", "unnamed_test")
            start_time = time.perf_counter()
            try:
                # Simulate execution based on test_type
                status, metrics = await self._execute_test(test_type, t)
                exec_time = time.perf_counter() - start_time

                tr = TestResult(
                    test_run_id=test_run.id,
                    test_name=test_name,
                    test_type=test_type,
                    status="passed" if status else "failed",
                    passed=bool(status),
                    input_data=t,
                    expected_output=t.get("expected_output"),
                    actual_output=metrics.get("actual_output"),
                    metrics=metrics,
                    execution_time=exec_time,
                )
                self.db.add(tr)
                await self.db.commit()
                await self.db.refresh(tr)

                results_payload.append({
                    "id": tr.id,
                    "name": test_name,
                    "status": tr.status,
                    "metrics": metrics,
                    "execution_time": exec_time
                })

                if status:
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                logger.error(f"Test '{test_name}' failed to execute: {e}")
                exec_time = time.perf_counter() - start_time
                tr = TestResult(
                    test_run_id=test_run.id,
                    test_name=test_name,
                    test_type=test_type,
                    status="error",
                    passed=False,
                    input_data=t,
                    error_message=str(e),
                    execution_time=exec_time,
                )
                self.db.add(tr)
                await self.db.commit()
                await self.db.refresh(tr)
                results_payload.append({
                    "id": tr.id,
                    "name": test_name,
                    "status": "error",
                    "error": str(e),
                    "execution_time": exec_time
                })
                failed += 1

        # Update TestRun summary
        total = passed + failed
        pass_rate = (passed / total) if total else 0.0
        test_run.status = "completed"
        test_run.completed_at = datetime.utcnow()
        test_run.total_tests = total
        test_run.passed_tests = passed
        test_run.failed_tests = failed
        test_run.pass_rate = pass_rate
        test_run.results = results_payload
        test_run.metrics = {
            "pass_rate": pass_rate,
            "total": total,
            "avg_execution_time": sum([r.get("execution_time", 0) for r in results_payload]) / total if total else 0,
        }
        await self.db.commit()
        await self.db.refresh(test_run)

        return test_run

    async def _execute_test(self, test_type: str, test_def: Dict[str, Any]):
        """Execute a single test (placeholder logic)"""
        # Basic heuristics for now
        metrics = {}
        status = True
        if test_type == "rag":
            # e.g., check presence of expected context keywords
            query = test_def.get("query", "")
            expected_ctx = test_def.get("expected_context", "")
            actual_output = f"Answer about: {query[:32]}..."
            relevance = 0.8 if expected_ctx else 0.5
            metrics = {"relevance": relevance, "actual_output": actual_output}
            status = relevance >= 0.7
        elif test_type == "summarization":
            original = test_def.get("original_text", "")
            summary = test_def.get("summary", "")
            compression = (len(summary.split()) / max(1, len(original.split())))
            metrics = {"compression": compression, "actual_output": summary}
            status = 0.1 <= compression <= 0.4
        elif test_type == "multi_agent":
            steps = test_def.get("steps", ["tool_1", "tool_2"]) 
            success_steps = int(len(steps) * 0.9)
            metrics = {"steps": steps, "success_steps": success_steps}
            status = success_steps == len(steps)
        else:
            metrics = {"note": "unknown test type"}
            status = False
        return status, metrics

    async def get_test_run(self, run_id: int) -> Optional[TestRun]:
        res = await self.db.execute(select(TestRun).where(TestRun.id == run_id))
        return res.scalar_one_or_none()

    async def get_test_results(self, run_id: int) -> List[Dict[str, Any]]:
        res = await self.db.execute(select(TestResult).where(TestResult.test_run_id == run_id))
        rows = res.scalars().all()
        return [
            {
                "id": r.id,
                "test_name": r.test_name,
                "status": r.status,
                "passed": r.passed,
                "metrics": r.metrics,
                "execution_time": r.execution_time,
                "created_at": r.created_at.isoformat() if r.created_at else None
            } for r in rows
        ]

    async def validate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        errors, warnings = [], []
        if not isinstance(config, dict):
            return {"valid": False, "errors": ["Config must be a JSON/YAML object"]}
        if "tests" not in config or not isinstance(config["tests"], list):
            errors.append("Missing 'tests' array in config")
        if len(config.get("tests", [])) == 0:
            warnings.append("Tests array is empty")
        return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings}

    async def parse_config_file(self, content: bytes, filename: str) -> Dict[str, Any]:
        if filename.lower().endswith((".yml", ".yaml")):
            return yaml.safe_load(content) or {}
        return json.loads(content.decode("utf-8"))

    async def cancel_test_run(self, run_id: int) -> bool:
        tr = await self.get_test_run(run_id)
        if not tr or tr.status != "running":
            return False
        tr.status = "cancelled"
        await self.db.commit()
        return True

