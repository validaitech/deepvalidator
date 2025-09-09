from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.orchestrator.agent_manager import AgentManager
from app.schemas.agents import AgentTestRequest, AgentTestResponse
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)

@router.post("/test", response_model=AgentTestResponse)
async def test_agent(
    request: AgentTestRequest,
    db: AsyncSession = Depends(get_db)
):
    """Test multi-tool calling agent"""
    try:
        agent_manager = AgentManager()
        
        # Run agent test
        result = await agent_manager.test_agent(
            agent_config=request.agent_config,
            test_scenario=request.test_scenario,
            tools=request.tools
        )
        
        logger.info(f"Agent test completed with success rate: {result['success_rate']}")
        
        return AgentTestResponse(
            test_id=result["test_id"],
            agent_name=request.agent_config.get("name", "unnamed_agent"),
            success_rate=result["success_rate"],
            results=result["results"],
            metrics=result["metrics"],
            passed=result["success_rate"] >= 0.8
        )
        
    except Exception as e:
        logger.error(f"Agent test failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent test failed: {str(e)}"
        )

@router.post("/workflow/test")
async def test_workflow(
    workflow_config: Dict[str, Any],
    test_inputs: List[Dict[str, Any]],
    db: AsyncSession = Depends(get_db)
):
    """Test multi-agent workflow"""
    try:
        agent_manager = AgentManager()
        
        # Run workflow test
        results = await agent_manager.test_workflow(
            workflow_config=workflow_config,
            test_inputs=test_inputs
        )
        
        success_rate = len([r for r in results if r["status"] == "success"]) / len(results)
        
        logger.info(f"Workflow test completed with success rate: {success_rate}")
        
        return {
            "workflow_id": workflow_config.get("id", "workflow_test"),
            "success_rate": success_rate,
            "results": results,
            "total_tests": len(test_inputs),
            "passed": success_rate >= 0.8
        }
        
    except Exception as e:
        logger.error(f"Workflow test failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Workflow test failed: {str(e)}"
        )

@router.get("/tools")
async def list_available_tools():
    """Get list of available tools for agents"""
    tools = {
        "search": {
            "name": "Web Search",
            "description": "Search the web for information",
            "parameters": ["query", "num_results"]
        },
        "calculator": {
            "name": "Calculator",
            "description": "Perform mathematical calculations",
            "parameters": ["expression"]
        },
        "database": {
            "name": "Database Query",
            "description": "Query database for information",
            "parameters": ["query", "table"]
        },
        "file_reader": {
            "name": "File Reader",
            "description": "Read and process files",
            "parameters": ["file_path", "file_type"]
        },
        "api_caller": {
            "name": "API Caller",
            "description": "Make HTTP API calls",
            "parameters": ["url", "method", "headers", "body"]
        }
    }
    
    return {"tools": tools}

@router.post("/tools/validate")
async def validate_tool_config(
    tool_config: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """Validate tool configuration"""
    try:
        agent_manager = AgentManager()
        validation_result = await agent_manager.validate_tool_config(tool_config)
        
        return {
            "valid": validation_result["valid"],
            "errors": validation_result.get("errors", []),
            "warnings": validation_result.get("warnings", [])
        }
        
    except Exception as e:
        logger.error(f"Tool config validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Tool config validation failed"
        )
