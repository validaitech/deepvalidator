from typing import Dict, Any, List
from pydantic import BaseModel

class AgentTestRequest(BaseModel):
    agent_config: Dict[str, Any]
    test_scenario: Dict[str, Any]
    tools: List[str]

class AgentTestResponse(BaseModel):
    test_id: str
    agent_name: str
    success_rate: float
    results: List[Dict[str, Any]]
    metrics: Dict[str, Any]
    passed: bool
