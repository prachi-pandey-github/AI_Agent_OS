from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import asyncio
import logging

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """Abstract base class for all agents in the AI Agent OS."""
    
    def __init__(self, agent_id: str, name: str, description: str):
        self.agent_id = agent_id
        self.name = name
        self.description = description
        self.is_active = False
        self.memory = {}  # Simple in-memory storage for agent-specific data
    
    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data and return results.
        
        Args:
            input_data: Dictionary containing input data for the agent
            
        Returns:
            Dictionary containing the agent's output
        """
        pass
    
    async def start(self):
        """Start the agent."""
        self.is_active = True
        logger.info(f"Agent {self.name} (ID: {self.agent_id}) started")
    
    async def stop(self):
        """Stop the agent."""
        self.is_active = False
        logger.info(f"Agent {self.name} (ID: {self.agent_id}) stopped")
    
    def update_memory(self, key: str, value: Any):
        """Update agent's memory."""
        self.memory[key] = value
    
    def get_memory(self, key: str) -> Any:
        """Retrieve from agent's memory."""
        return self.memory.get(key)
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent's current status."""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "description": self.description,
            "is_active": self.is_active,
            "memory_keys": list(self.memory.keys())
        }

# Example concrete agents
class PlannerAgent(BaseAgent):
    """Agent responsible for task planning and decomposition."""
    
    def __init__(self):
        super().__init__(
            agent_id="planner_001",
            name="Planner Agent",
            description="Responsible for breaking down complex tasks into manageable sub-tasks"
        )
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a task and decompose it into sub-tasks."""
        task = input_data.get("task", "")
        if not task:
            return {"error": "No task provided"}
        
        # Simple task decomposition (in a real system, this would be more sophisticated)
        sub_tasks = [
            f"Analyze requirements for: {task}",
            f"Research background information for: {task}",
            f"Develop solution approach for: {task}",
            f"Implement solution for: {task}",
            f"Review and test: {task}"
        ]
        
        # Update agent memory
        self.update_memory("last_task", task)
        self.update_memory("last_sub_tasks", sub_tasks)
        
        return {
            "agent_id": self.agent_id,
            "agent_name": self.name,
            "input_task": task,
            "sub_tasks": sub_tasks,
            "status": "completed"
        }

class MemoryAgent(BaseAgent):
    """Agent responsible for managing short-term and long-term memory."""
    
    def __init__(self):
        super().__init__(
            agent_id="memory_001",
            name="Memory Agent",
            description="Manages storage and retrieval of information in various memory systems"
        )
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process memory-related operations."""
        operation = input_data.get("operation", "store")
        key = input_data.get("key")
        value = input_data.get("value")
        
        if operation == "store" and key is not None:
            self.update_memory(key, value)
            return {
                "agent_id": self.agent_id,
                "agent_name": self.name,
                "operation": "store",
                "key": key,
                "status": "completed"
            }
        elif operation == "retrieve" and key is not None:
            retrieved_value = self.get_memory(key)
            return {
                "agent_id": self.agent_id,
                "agent_name": self.name,
                "operation": "retrieve",
                "key": key,
                "value": retrieved_value,
                "status": "completed"
            }
        else:
            return {
                "agent_id": self.agent_id,
                "agent_name": self.name,
                "operation": operation,
                "error": "Invalid operation or missing parameters",
                "status": "failed"
            }

# Additional agents would follow similar patterns...
# For brevity, we'll create placeholder classes for other agent types

class ResearchAgent(BaseAgent):
    """Agent responsible for information gathering and research."""
    
    def __init__(self):
        super().__init__(
            agent_id="research_001",
            name="Research Agent",
            description="Gathers information from various sources to support tasks"
        )
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        query = input_data.get("query", "")
        return {
            "agent_id": self.agent_id,
            "agent_name": self.name,
            "query": query,
            "findings": [f"Finding 1 for {query}", f"Finding 2 for {query}"],
            "sources": ["source1", "source2"],
            "status": "completed"
        }

class CriticAgent(BaseAgent):
    """Agent responsible for evaluating outputs and providing feedback."""
    
    def __init__(self):
        super().__init__(
            agent_id="critic_001",
            name="Critic Agent",
            description="Evaluates agent outputs and provides constructive feedback"
        )
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        output_to_evaluate = input_data.get("output", "")
        criteria = input_data.get("criteria", ["accuracy", "relevance", "completeness"])
        
        # Simple evaluation (would be more sophisticated in practice)
        feedback = {
            "accuracy": 0.8,
            "relevance": 0.9,
            "completeness": 0.7,
            "comments": "Output is generally good but could be improved in completeness."
        }
        
        return {
            "agent_id": self.agent_id,
            "agent_name": self.name,
            "evaluated_output": output_to_evaluate,
            "criteria": criteria,
            "feedback": feedback,
            "status": "completed"
        }

class DocumentAgent(BaseAgent):
    """Agent responsible for document processing and parsing."""
    
    def __init__(self):
        super().__init__(
            agent_id="document_001",
            name="Document Agent",
            description="Processes, parses, and extracts information from documents"
        )
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        document_type = input_data.get("document_type", "text")
        content = input_data.get("content", "")
        
        # Simple document processing
        processed_info = {
            "type": document_type,
            "length": len(content),
            "word_count": len(content.split()) if content else 0,
            "key_phrases": ["example phrase 1", "example phrase 2"] if content else []
        }
        
        return {
            "agent_id": self.agent_id,
            "agent_name": self.name,
            "document_type": document_type,
            "processed_info": processed_info,
            "status": "completed"
        }

class ToolAgent(BaseAgent):
    """Agent responsible for executing tools and external APIs."""
    
    def __init__(self):
        super().__init__(
            agent_id="tool_001",
            name="Tool Agent",
            description="Executes various tools and interacts with external systems"
        )
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        tool_name = input_data.get("tool_name", "")
        tool_params = input_data.get("params", {})
        
        # Simulate tool execution
        result = {
            "tool": tool_name,
            "params": tool_params,
            "output": f"Executed {tool_name} with params {tool_params}",
            "success": True
        }
        
        return {
            "agent_id": self.agent_id,
            "agent_name": self.name,
            "tool_result": result,
            "status": "completed"
        }