from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

try:
    from backend.orchestrator.orchestrator import orchestrator
except ImportError:
    from orchestrator.orchestrator import orchestrator

router = APIRouter(prefix="/agents", tags=["agents"])

@router.get("", response_model=List[Dict[str, Any]])
async def list_agents():
    """List all registered agents."""
    return orchestrator.list_agents()

@router.get("/{agent_id}", response_model=Dict[str, Any])
async def get_agent(agent_id: str):
    """Get a specific agent by ID."""
    agent = orchestrator.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent.get_status()

@router.post("/{agent_id}/start")
async def start_agent(agent_id: str):
    """Start a specific agent."""
    agent = orchestrator.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    await agent.start()
    return {"message": f"Agent {agent_id} started"}

@router.post("/{agent_id}/stop")
async def stop_agent(agent_id: str):
    """Stop a specific agent."""
    agent = orchestrator.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    await agent.stop()
    return {"message": f"Agent {agent_id} stopped"}

@router.post("/workflow/{workflow_name}")
async def execute_workflow(workflow_name: str, input_data: Dict[str, Any]):
    """Execute a predefined workflow."""
    result = await orchestrator.execute_workflow(workflow_name, input_data)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@router.post("/task")
async def process_task(task_description: str):
    """Process a task using the agent orchestrator."""
    result = await orchestrator.process_task(task_description)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result