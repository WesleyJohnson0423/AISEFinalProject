"""
MCP Client Implementation - Official Standard
Author: Jinghang Sun
Student ID: 12583592

This module implements an MCP client following the official standard.
"""

import json
import uuid
from typing import Dict, Any, Optional
from .server_v2 import MCPServerV2
from .protocol_v2 import MCPTool, MCPResource, MCPPrompt, JSONRPCRequest, JSONRPCResponse


class MCPClientV2:
    """
    MCP Client implementing official standard
    """
    
    def __init__(self, agent_id: str, server: MCPServerV2):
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
    ) -> Any:
        """
        Send a request to another agent (backward compatibility)
        
        Args:
            receiver: ID of the receiving agent
            method: Method name to call
            params: Parameters for the method
            timeout: Maximum time to wait for response
            
        Returns:
            Response result
        """
        result = await self.server.send_request(
            sender=self.agent_id,
            receiver=receiver,
            method=method,
            params=params,
            timeout=timeout
        )
        return result
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """
        Call an MCP tool (official standard method)
        
        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments
            
        Returns:
            Tool execution result
        """
        request = JSONRPCRequest(
            id=str(uuid.uuid4()),
            method="tools/call",
            params={
                "name": tool_name,
                "arguments": arguments
            }
        )
        
        response_str = await self.server.handle_message(
            json.dumps(request.to_dict()),
            self.agent_id
        )
        
        if response_str:
            response_data = json.loads(response_str)
            response = JSONRPCResponse(**response_data)
            
            if response.error:
                raise Exception(f"Tool call failed: {response.error.get('message', 'Unknown error')}")
            
            return response.result.get("result") if isinstance(response.result, dict) else response.result
        
        return None
    
    async def list_tools(self) -> list:
        """
        List all available MCP tools
        
        Returns:
            List of tool definitions
        """
        request = JSONRPCRequest(
            id=str(uuid.uuid4()),
            method="tools/list",
            params={}
        )
        
        response_str = await self.server.handle_message(
            json.dumps(request.to_dict()),
            self.agent_id
        )
        
        if response_str:
            response_data = json.loads(response_str)
            response = JSONRPCResponse(**response_data)
            
            if response.error:
                raise Exception(f"Failed to list tools: {response.error.get('message', 'Unknown error')}")
            
            return response.result.get("tools", []) if isinstance(response.result, dict) else []
        
        return []
    
    async def list_resources(self) -> list:
        """
        List all available MCP resources
        
        Returns:
            List of resource definitions
        """
        request = JSONRPCRequest(
            id=str(uuid.uuid4()),
            method="resources/list",
            params={}
        )
        
        response_str = await self.server.handle_message(
            json.dumps(request.to_dict()),
            self.agent_id
        )
        
        if response_str:
            response_data = json.loads(response_str)
            response = JSONRPCResponse(**response_data)
            
            if response.error:
                raise Exception(f"Failed to list resources: {response.error.get('message', 'Unknown error')}")
            
            return response.result.get("resources", []) if isinstance(response.result, dict) else []
        
        return []
    
    async def send_notification(self, event: str, data: Dict[str, Any]):
        """
        Send a notification (backward compatibility)
        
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

