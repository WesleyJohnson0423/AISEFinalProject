"""
Agent Message Client (Legacy - moved to agent_messaging/)
Author: Jinghang Sun
Student ID: 12583592

DEPRECATED: This module has been moved to agent_messaging/client.py
Please use: from agent_messaging import AgentMessageClient

This module was originally named "MCP Client" but it's actually for
agent-to-agent communication, not MCP (Model Context Protocol).
MCP is used for agents to access external tools, not for agent communication.
"""

from typing import Dict, Any, Optional
from .server import MCPServer
from .protocol import MCPRequest, MCPResponse


class MCPClient:
    """
    MCP Client that agents use to communicate with other agents
    """
    
    def __init__(self, agent_id: str, server: MCPServer):
        """
        Initialize MCP client
        
        Args:
            agent_id: Unique identifier for this agent
            server: MCP server instance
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
    ) -> MCPResponse:
        """
        Send a request to another agent
        
        Args:
            receiver: ID of the receiving agent
            method: Method name to call
            params: Parameters for the method
            timeout: Maximum time to wait for response
            
        Returns:
            MCPResponse with the result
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

