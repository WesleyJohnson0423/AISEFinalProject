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
from .protocol_v2 import (
    MCPTool, MCPResource, MCPPrompt, 
    JSONRPCRequest, JSONRPCResponse, JSONRPCNotification,
    MCPClientCapabilities, MCPClientInfo, MCPServerInfo, MCPServerCapabilities
)


class MCPClientV2:
    """
    MCP Client implementing official standard
    """
    
    def __init__(
        self, 
        agent_id: str, 
        server: MCPServerV2,
        client_name: str = "mcp-client",
        client_version: str = "1.0.0"
    ):
        """
        Initialize MCP client
        
        Args:
            agent_id: Unique identifier for this agent
            server: MCP server instance
            client_name: Client name for initialization
            client_version: Client version for initialization
        """
        self.agent_id = agent_id
        self.server = server
        self.message_handler: Optional[callable] = None
        self.client_name = client_name
        self.client_version = client_version
        self.protocol_version = "2024-11-05"  # Official MCP protocol version
        self.initialized = False
        self.server_info: Optional[MCPServerInfo] = None
        self.server_capabilities: Optional[MCPServerCapabilities] = None
        self.client_capabilities = MCPClientCapabilities(
            tools={},
            resources={},
            prompts={}
        )
    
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
    
    async def initialize(self) -> Dict[str, Any]:
        """
        Initialize MCP connection (lifecycle management)
        Sends initialize request to server and performs capability negotiation
        
        Returns:
            Server response with capabilities and info
            
        Raises:
            Exception: If initialization fails
        """
        if self.initialized:
            raise Exception("Client already initialized")
        
        request = JSONRPCRequest(
            id=str(uuid.uuid4()),
            method="initialize",
            params={
                "protocolVersion": self.protocol_version,
                "capabilities": self.client_capabilities.dict(),
                "clientInfo": {
                    "name": self.client_name,
                    "version": self.client_version
                }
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
                raise Exception(f"Initialization failed: {response.error.get('message', 'Unknown error')}")
            
            result = response.result if isinstance(response.result, dict) else {}
            
            # Store server information
            server_info_dict = result.get("serverInfo", {})
            self.server_info = MCPServerInfo(**server_info_dict) if server_info_dict else None
            
            server_capabilities_dict = result.get("capabilities", {})
            self.server_capabilities = MCPServerCapabilities(**server_capabilities_dict) if server_capabilities_dict else None
            
            # Validate protocol version
            server_protocol_version = result.get("protocolVersion", "")
            if server_protocol_version != self.protocol_version:
                raise Exception(f"Protocol version mismatch. Client: {self.protocol_version}, Server: {server_protocol_version}")
            
            self.initialized = True
            print(f"[MCP Client] Initialized with server: {self.server_info.name if self.server_info else 'unknown'} v{self.server_info.version if self.server_info else 'unknown'}")
            
            return result
        
        raise Exception("No response from server during initialization")
    
    async def shutdown(self):
        """
        Shutdown MCP connection (lifecycle management)
        Sends shutdown request to server
        
        Raises:
            Exception: If shutdown fails
        """
        if not self.initialized:
            raise Exception("Client not initialized")
        
        request = JSONRPCRequest(
            id=str(uuid.uuid4()),
            method="shutdown",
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
                raise Exception(f"Shutdown failed: {response.error.get('message', 'Unknown error')}")
            
            self.initialized = False
            print(f"[MCP Client] Shutdown completed")
            return
        
        raise Exception("No response from server during shutdown")
    
    async def exit(self):
        """
        Send exit notification to server (lifecycle management)
        Should be called after shutdown
        """
        notification = JSONRPCNotification(
            method="notifications/exit",
            params={}
        )
        
        await self.server.handle_message(
            json.dumps(notification.to_dict()),
            self.agent_id
        )
        
        print(f"[MCP Client] Exit notification sent")
    
    def unregister(self):
        """Unregister this client from the server"""
        self.server.unregister_agent(self.agent_id)

