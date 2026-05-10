import asyncio
import logging
from typing import Dict, List, Any, Optional

try:
    from backend.agents.base_agent import BaseAgent, PlannerAgent, MemoryAgent, ResearchAgent, CriticAgent, DocumentAgent, ToolAgent
except ImportError:
    from agents.base_agent import BaseAgent, PlannerAgent, MemoryAgent, ResearchAgent, CriticAgent, DocumentAgent, ToolAgent

logger = logging.getLogger(__name__)

class Orchestrator:
    """Main orchestrator for managing AI agents in the AI Agent OS."""
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.workflows: Dict[str, List[Dict[str, Any]]] = {}
        self.is_running = False
        self._initialize_default_agents()
    
    def _initialize_default_agents(self):
        """Initialize the default set of agents."""
        default_agents = [
            PlannerAgent(),
            MemoryAgent(),
            ResearchAgent(),
            CriticAgent(),
            DocumentAgent(),
            ToolAgent()
        ]
        
        for agent in default_agents:
            self.register_agent(agent)
    
    def register_agent(self, agent: BaseAgent):
        """Register an agent with the orchestrator."""
        self.agents[agent.agent_id] = agent
        logger.info(f"Registered agent: {agent.name} (ID: {agent.agent_id})")
    
    def unregister_agent(self, agent_id: str):
        """Unregister an agent from the orchestrator."""
        if agent_id in self.agents:
            agent = self.agents.pop(agent_id)
            logger.info(f"Unregistered agent: {agent.name} (ID: {agent.agent_id})")
    
    async def start_all_agents(self):
        """Start all registered agents."""
        for agent in self.agents.values():
            await agent.start()
        self.is_running = True
        logger.info("All agents started")
    
    async def stop_all_agents(self):
        """Stop all registered agents."""
        for agent in self.agents.values():
            await agent.stop()
        self.is_running = False
        logger.info("All agents stopped")
    
    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Get an agent by its ID."""
        return self.agents.get(agent_id)
    
    def list_agents(self) -> List[Dict[str, Any]]:
        """List all registered agents with their status."""
        return [agent.get_status() for agent in self.agents.values()]
    
    async def execute_workflow(self, workflow_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a predefined workflow."""
        if workflow_name not in self.workflows:
            return {"error": f"Workflow '{workflow_name}' not found"}
        
        workflow = self.workflows[workflow_name]
        results = {}
        current_data = input_data.copy()
        
        for step in workflow:
            agent_id = step.get("agent_id")
            operation = step.get("operation", "process")
            step_input = step.get("input", {})
            
            # Merge step input with current data
            step_input.update(current_data)
            
            agent = self.get_agent(agent_id)
            if not agent:
                results[agent_id] = {"error": f"Agent '{agent_id}' not found"}
                continue
            
            try:
                if operation == "process":
                    result = await agent.process(step_input)
                elif operation == "start":
                    await agent.start()
                    result = {"status": "started"}
                elif operation == "stop":
                    await agent.stop()
                    result = {"status": "stopped"}
                else:
                    result = {"error": f"Unknown operation '{operation}'"}
                
                results[agent_id] = result
                
                # Update current data with result for next step
                if isinstance(result, dict) and "error" not in result:
                    current_data.update(result)
                    
            except Exception as e:
                logger.error(f"Error executing step for agent {agent_id}: {str(e)}")
                results[agent_id] = {"error": str(e)}
        
        return {
            "workflow": workflow_name,
            "input": input_data,
            "results": results,
            "output": current_data
        }
    
    def create_workflow(self, name: str, steps: List[Dict[str, Any]]):
        """Create a new workflow."""
        self.workflows[name] = steps
        logger.info(f"Created workflow: {name}")
    
    async def process_task(self, task_description: str) -> Dict[str, Any]:
        """Process a task using the default planner-executor workflow."""
        # This would typically involve:
        # 1. Planner agent breaks down the task
        # 2. Executor agents work on sub-tasks
        # 3. Critic agent evaluates results
        # 4. Memory agent stores results
        
        # For now, we'll use a simple sequential approach
        planner = self.get_agent("planner_001")
        if not planner:
            return {"error": "Planner agent not available"}
        
        # Step 1: Plan the task
        plan_result = await planner.process({"task": task_description})
        if "error" in plan_result:
            return plan_result
        
        # Step 2: Execute sub-tasks (simplified)
        sub_tasks = plan_result.get("sub_tasks", [])
        task_results = []
        
        for i, sub_task in enumerate(sub_tasks):
            # Assign different agents to different sub-tasks in round-robin fashion
            agent_ids = ["research_001", "document_001", "tool_001"]
            agent_id = agent_ids[i % len(agent_ids)]
            agent = self.get_agent(agent_id)
            
            if agent:
                result = await agent.process({
                    "task": sub_task,
                    "step": i + 1,
                    "total_steps": len(sub_tasks)
                })
                task_results.append(result)
        
        # Step 3: Critic evaluation
        critic = self.get_agent("critic_001")
        critic_result = {}
        if critic:
            critic_result = await critic.process({
                "output": str(task_results),
                "criteria": ["accuracy", "relevance", "completeness"]
            })
        
        # Step 4: Store in memory
        memory_agent = self.get_agent("memory_001")
        memory_result = {}
        if memory_agent:
            memory_result = await memory_agent.process({
                "operation": "store",
                "key": f"task_{hash(task_description)}",
                "value": {
                    "task": task_description,
                    "plan": plan_result,
                    "results": task_results,
                    "critique": critic_result
                }
            })
        
        return {
            "task": task_description,
            "plan": plan_result,
            "sub_task_results": task_results,
            "critique": critic_result,
            "memory_storage": memory_result
        }

# Global orchestrator instance
orchestrator = Orchestrator()