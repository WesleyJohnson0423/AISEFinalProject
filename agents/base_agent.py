"""
Base Agent Class
Author: Jinghang Sun
Student ID: 12583592

This module defines the base class for all agents in the multi-agent system.
Agents use the messaging system for agent-to-agent communication.
For accessing external tools, use BaseAgentV2 with MCP.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from agent_messaging.client import AgentMessageClient
from utils.llm_client import LLMClient
from tracking.usage_tracker import UsageTracker


class BaseAgent(ABC):
    """
    Base class for all agents in the multi-agent system.
    
    This class uses the agent messaging system for agent-to-agent communication.
    This is separate from MCP (Model Context Protocol).
    
    For accessing external tools (filesystem, database, APIs), use BaseAgentV2 with MCP.
    """
    
    def __init__(
        self,
        agent_id: str,
        message_client: AgentMessageClient,
        llm_client: LLMClient,
        usage_tracker: Optional[UsageTracker] = None
    ):
        """
        Initialize the agent
        
        Args:
            agent_id: Unique identifier for this agent
            message_client: Message client for agent-to-agent communication
            llm_client: LLM client for generating content
            usage_tracker: Optional usage tracker
        """
        self.agent_id = agent_id
        self.message_client = message_client
        self.llm_client = llm_client
        self.usage_tracker = usage_tracker
        
        # Register with message server
        self.message_client.register(self.handle_message)
    
    async def handle_message(
        self,
        method: str,
        params: Dict[str, Any],
        sender: str
    ) -> Any:
        """
        Handle incoming agent messages
        
        Args:
            method: Method name to execute
            params: Parameters for the method
            sender: ID of the sending agent
            
        Returns:
            Result of the method execution
        """
        try:
            print(f"[{self.agent_id}] Handling message: method={method}, sender={sender}")
            
            if method == "notification":
                await self.handle_notification(params.get("event"), params.get("data", {}), sender)
                return {"status": "notification_handled"}
            
            # Route to specific handler method
            handler_name = f"handle_{method}"
            print(f"[{self.agent_id}] Looking for handler: {handler_name}")
            
            if hasattr(self, handler_name):
                handler = getattr(self, handler_name)
                if callable(handler):
                    print(f"[{self.agent_id}] Calling handler {handler_name}")
                    result = await handler(params, sender)
                    print(f"[{self.agent_id}] Handler {handler_name} completed successfully")
                    return result
                else:
                    raise ValueError(f"Handler {handler_name} is not callable")
            else:
                available_methods = [name.replace("handle_", "") for name in dir(self) if name.startswith("handle_") and callable(getattr(self, name))]
                raise ValueError(f"Unknown method: {method}. Available methods: {available_methods}")
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"[{self.agent_id}] ERROR in handle_message: {str(e)}")
            print(f"[{self.agent_id}] Full traceback:\n{error_trace}")
            raise
    
    async def handle_notification(self, event: str, data: Dict[str, Any], sender: str):
        """
        Handle incoming notifications (can be overridden by subclasses)
        
        Args:
            event: Event name
            data: Event data
            sender: ID of the sending agent
        """
        pass
    
    @abstractmethod
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task (must be implemented by subclasses)
        
        Args:
            task: Task description and parameters
            
        Returns:
            Task execution result
        """
        pass
    
    async def send_request(
        self,
        receiver: str,
        method: str,
        params: Dict[str, Any]
    ) -> Any:
        """
        Send a request to another agent
        
        Args:
            receiver: ID of the receiving agent
            method: Method name to call
            params: Parameters for the method
            
        Returns:
            Response from the other agent
        """
        response = await self.message_client.send_request(receiver, method, params)
        if response.error:
            raise Exception(f"Request failed: {response.error}")
        return response.result
    
    async def send_notification(self, event: str, data: Dict[str, Any]):
        """
        Send a notification to all agents
        
        Args:
            event: Event name
            data: Event data
        """
        await self.message_client.send_notification(event, data)
    
    def cleanup(self):
        """Clean up resources"""
        self.message_client.unregister()

