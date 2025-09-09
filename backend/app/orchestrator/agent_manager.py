import uuid
from typing import Dict, Any, List

from app.core.logging import get_logger

logger = get_logger(__name__)

class AgentManager:
    """Manager for testing multi-tool calling agents and workflows"""

    async def test_agent(self, agent_config: Dict[str, Any], test_scenario: Dict[str, Any], tools: List[str]) -> Dict[str, Any]:
        """Simulate agent execution across tools"""
        steps = test_scenario.get("steps", [
            {"tool": tools[0] if tools else "search", "input": test_scenario.get("input", "")},
        ])

        results = []
        successes = 0
        for idx, step in enumerate(steps, start=1):
            tool = step.get("tool", "unknown")
            # Simulate a success if tool is known and input exists
            ok = tool in tools and bool(step.get("input"))
            results.append({
                "step": idx,
                "tool": tool,
                "status": "success" if ok else "failure",
                "output": f"{tool} processed step {idx}",
            })
            if ok:
                successes += 1

        success_rate = successes / len(steps) if steps else 0
        return {
            "test_id": f"agt_{uuid.uuid4().hex[:8]}",
            "results": results,
            "success_rate": success_rate,
            "metrics": {
                "total_steps": len(steps),
                "successful_steps": successes,
            }
        }

    async def test_workflow(self, workflow_config: Dict[str, Any], test_inputs: List[Dict[str, Any]]):
        """Simulate a full multi-agent workflow across inputs"""
        results = []
        for case in test_inputs:
            steps = workflow_config.get("steps", ["agent_a", "agent_b"])  # simple names
            ok = len(steps) > 0 and bool(case.get("input"))
            results.append({
                "input": case.get("input"),
                "status": "success" if ok else "failure",
                "steps": steps,
            })
        return results

    async def validate_tool_config(self, tool_config: Dict[str, Any]) -> Dict[str, Any]:
        errors, warnings = [], []
        if "name" not in tool_config:
            errors.append("Tool config missing 'name'")
        if "parameters" in tool_config and not isinstance(tool_config["parameters"], list):
            errors.append("'parameters' must be a list")
        return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings}

