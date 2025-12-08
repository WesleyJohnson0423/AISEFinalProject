"""
Agent Messaging Client
Author: Jinghang Sun
Student ID: 12583592

This module implements the message client for agent-to-agent communication.
This is a separate system from MCP (Model Context Protocol).
MCP is used for agents to access external tools, not for agent communication.
"""

from typing import Dict, Any, Optional
from .server import AgentMessageServer
from .protocol import AgentRequest, AgentResponse


class AgentMessageClient:
    """
    Message client that agents use to communicate with other agents.
    This is for agent-to-agent communication, not MCP.
    """
    
    def __init__(self, agent_id: str, server: AgentMessageServer):
        """
        Initialize message client
        
        Args:
            agent_id: Unique identifier for this agent
            server: Message server instance
        """
        self.agent_id = agent_id
        self.server = server
        self.message_handler: Optional[callable] = None
    
    def register(self, handler: callable):
        """
        Register this client with the server
        
        Args:
            handler: Function to handle incoming messages
        """
        self.message_handler = handler
        self.server.register_agent(self.agent_id, handler)
    
    async def send_request(
        self,
        receiver: str,
        method: str,
        params: Dict[str, Any],
        timeout: float = 30.0
    ) -> AgentResponse:
        """
        Send a request to another agent
        
        Args:
            receiver: ID of the receiving agent
            method: Method name to call
            params: Parameters for the method
            timeout: Maximum time to wait for response
            
        Returns:
            AgentResponse with the result
        """
        return await self.server.send_request(
            sender=self.agent_id,
            receiver=receiver,
            method=method,
            params=params,
            timeout=timeout
        )
    
    async def send_notification(self, event: str, data: Dict[str, Any]):
        """
        Send a notification to all agents
        
        Args:
            event: Event name
            data: Event data
        """
        await self.server.send_notification(
            sender=self.agent_id,
            event=event,
            data=data
        )
    
    def unregister(self):
        """Unregister this client from the server"""
        self.server.unregister_agent(self.agent_id)

