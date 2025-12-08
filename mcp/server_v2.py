"""
MCP Server Implementation - Official Standard
Author: Jinghang Sun
Student ID: 12583592

This module implements an MCP server following the official standard
based on JSON-RPC 2.0.
"""

import asyncio
import json
import uuid
from typing import Dict, Callable, Optional, Any, List, Union
from datetime import datetime

from .protocol_v2 import (
    JSONRPCRequest,
    JSONRPCResponse,
    JSONRPCNotification,
    MCPTool,
    MCPResource,
    MCPPrompt,
    MCPErrorCode,
    MCPServerCapabilities,
    MCPServerInfo,
    MCPClientCapabilities,
    MCPClientInfo,
    create_error_response,
    create_success_response,
    parse_jsonrpc_message
)


class MCPServerV2:
    """
    MCP Server implementing official standard (JSON-RPC 2.0 based)
    """
    
    def __init__(self, name: str = "ai-coder-server", version: str = "1.0.0"):
        """
        Initialize MCP server
        
        Args:
            name: Server name
            version: Server version
        """
        self.name = name
        self.version = version
        self.protocol_version = "2024-11-05"  # Official MCP protocol version
        self.agents: Dict[str, Callable] = {}
        self.tools: Dict[str, MCPTool] = {}
        self.resources: Dict[str, MCPResource] = {}
        self.prompts: Dict[str, MCPPrompt] = {}
        self.pending_requests: Dict[Union[str, int], asyncio.Future] = {}
        self.running = False
        
        # Lifecycle management
        self.initialized = False
        self.client_info: Optional[MCPClientInfo] = None
        self.client_capabilities: Optional[MCPClientCapabilities] = None
        self.server_info = MCPServerInfo(name=name, version=version)
        self.server_capabilities = MCPServerCapabilities(
            tools={},
            resources={},
            prompts={}
        )
    
    def register_agent(self, agent_id: str, handler: Callable):
        """
        Register an agent with the server
        
        Args:
            agent_id: Unique identifier for the agent
            handler: Callback function to handle messages for this agent
        """
        self.agents[agent_id] = handler
        print(f"[MCP Server] Agent {agent_id} registered")
    
    def register_tool(self, tool: MCPTool, handler: Callable):
        """
        Register an MCP tool
        
        Args:
            tool: Tool definition
            handler: Function to handle tool calls
        """
        self.tools[tool.name] = tool
        # Store handler with tool name
        if not hasattr(self, '_tool_handlers'):
            self._tool_handlers = {}
        self._tool_handlers[tool.name] = handler
        print(f"[MCP Server] Tool '{tool.name}' registered")
    
    def register_resource(self, resource: MCPResource):
        """
        Register an MCP resource
        
        Args:
            resource: Resource definition
        """
        self.resources[resource.uri] = resource
        print(f"[MCP Server] Resource '{resource.uri}' registered")
    
    def register_prompt(self, prompt: MCPPrompt):
        """
        Register an MCP prompt
        
        Args:
            prompt: Prompt definition
        """
        self.prompts[prompt.name] = prompt
        print(f"[MCP Server] Prompt '{prompt.name}' registered")
    
    async def handle_message(self, message_str: str, sender_id: Optional[str] = None) -> Optional[str]:
        """
        Handle an incoming JSON-RPC message
        
        Args:
            message_str: JSON string of the message
            sender_id: Optional sender ID for routing
            
        Returns:
            JSON string of response (None for notifications)
        """
        try:
            message = parse_jsonrpc_message(message_str)
            
            if isinstance(message, JSONRPCRequest):
                # Handle request (expects response)
                response = await self._handle_request(message, sender_id)
                return json.dumps(response.to_dict()) if response else None
            elif isinstance(message, JSONRPCNotification):
                # Handle notification (no response)
                await self._handle_notification(message, sender_id)
                return None
        except Exception as e:
            # Return error response
            error_response = create_error_response(
                request_id=None,
                error_code=MCPErrorCode.INTERNAL_ERROR,
                message=f"Error processing message: {str(e)}"
            )
            return json.dumps(error_response.to_dict())
    
    async def _handle_request(self, request: JSONRPCRequest, sender_id: Optional[str] = None) -> JSONRPCResponse:
        """
        Handle a JSON-RPC request
        
        Args:
            request: JSON-RPC request
            sender_id: Optional sender ID
            
        Returns:
            JSON-RPC response
        """
        try:
            # Route based on method name
            # MCP standard methods: initialize, shutdown, tools/list, tools/call, resources/list, prompts/list, etc.
            method = request.method
            
            # Lifecycle management methods (must be handled before initialization check)
            if method == "initialize":
                return await self._handle_initialize(request)
            
            elif method == "shutdown":
                return await self._handle_shutdown(request)
            
            # Check if server is initialized (except for initialize and shutdown)
            if not self.initialized and method not in ["initialize", "shutdown"]:
                return create_error_response(
                    request.id,
                    MCPErrorCode.INVALID_REQUEST,
                    "Server not initialized. Call 'initialize' first."
                )
            
            if method == "tools/list":
                # List all available tools
                tools_list = [tool.dict() for tool in self.tools.values()]
                return create_success_response(request.id, {"tools": tools_list})
            
            elif method == "tools/call":
                # Call a tool
                tool_name = request.params.get("name") if request.params else None
                arguments = request.params.get("arguments", {}) if request.params else {}
                
                if not tool_name or tool_name not in self.tools:
                    return create_error_response(
                        request.id,
                        MCPErrorCode.METHOD_NOT_FOUND,
                        f"Tool '{tool_name}' not found"
                    )
                
                # Call tool handler
                handler = self._tool_handlers.get(tool_name)
                if not handler:
                    return create_error_response(
                        request.id,
                        MCPErrorCode.INTERNAL_ERROR,
                        f"No handler registered for tool '{tool_name}'"
                    )
                
                # Execute tool
                if asyncio.iscoroutinefunction(handler):
                    result = await handler(arguments, sender_id)
                else:
                    result = handler(arguments, sender_id)
                
                return create_success_response(request.id, {"result": result})
            
            elif method == "resources/list":
                # List all available resources
                resources_list = [resource.dict() for resource in self.resources.values()]
                return create_success_response(request.id, {"resources": resources_list})
            
            elif method == "prompts/list":
                # List all available prompts
                prompts_list = [prompt.dict() for prompt in self.prompts.values()]
                return create_success_response(request.id, {"prompts": prompts_list})
            
            elif method.startswith("agent/"):
                # Custom agent communication (for backward compatibility)
                # Format: agent/{agent_id}/{method}
                parts = method.split("/")
                if len(parts) >= 3:
                    agent_id = parts[1]
                    agent_method = parts[2]
                    
                    if agent_id not in self.agents:
                        return create_error_response(
                            request.id,
                            MCPErrorCode.METHOD_NOT_FOUND,
                            f"Agent '{agent_id}' not found"
                        )
                    
                    handler = self.agents[agent_id]
                    params = request.params or {}
                    
                    # Call agent handler
                    if asyncio.iscoroutinefunction(handler):
                        result = await handler(agent_method, params, sender_id or "unknown")
                    else:
                        result = handler(agent_method, params, sender_id or "unknown")
                    
                    return create_success_response(request.id, {"result": result})
            
            else:
                return create_error_response(
                    request.id,
                    MCPErrorCode.METHOD_NOT_FOUND,
                    f"Method '{method}' not found"
                )
        
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            return create_error_response(
                request.id,
                MCPErrorCode.INTERNAL_ERROR,
                f"Internal error: {str(e)}",
                data={"traceback": error_trace}
            )
    
    async def _handle_initialize(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """
        Handle initialize request (MCP lifecycle management)
        
        Args:
            request: Initialize request
            
        Returns:
            Initialize response with server capabilities and info
        """
        if self.initialized:
            return create_error_response(
                request.id,
                MCPErrorCode.INVALID_REQUEST,
                "Server already initialized"
            )
        
        params = request.params or {}
        
        # Extract client information
        client_protocol_version = params.get("protocolVersion", "2024-11-05")
        client_capabilities_dict = params.get("capabilities", {})
        client_info_dict = params.get("clientInfo", {})
        
        # Validate protocol version
        if client_protocol_version != self.protocol_version:
            return create_error_response(
                request.id,
                MCPErrorCode.INVALID_REQUEST,
                f"Protocol version mismatch. Server supports '{self.protocol_version}', client requested '{client_protocol_version}'"
            )
        
        # Store client information
        self.client_info = MCPClientInfo(
            name=client_info_dict.get("name", "unknown-client"),
            version=client_info_dict.get("version", "1.0.0")
        )
        self.client_capabilities = MCPClientCapabilities(**client_capabilities_dict)
        
        # Update server capabilities based on registered tools/resources/prompts
        self.server_capabilities = MCPServerCapabilities(
            tools={"listChanged": False} if self.tools else {},
            resources={"subscribe": False, "listChanged": False} if self.resources else {},
            prompts={"listChanged": False} if self.prompts else {}
        )
        
        # Mark as initialized
        self.initialized = True
        
        print(f"[MCP Server] Initialized with client: {self.client_info.name} v{self.client_info.version}")
        print(f"[MCP Server] Protocol version: {self.protocol_version}")
        print(f"[MCP Server] Server capabilities: {self.server_capabilities.dict()}")
        print(f"[MCP Server] Client capabilities: {self.client_capabilities.dict()}")
        
        # Return initialize response
        result = {
            "protocolVersion": self.protocol_version,
            "capabilities": self.server_capabilities.dict(),
            "serverInfo": self.server_info.dict()
        }
        
        return create_success_response(request.id, result)
    
    async def _handle_shutdown(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """
        Handle shutdown request (MCP lifecycle management)
        
        Args:
            request: Shutdown request
            
        Returns:
            Shutdown response
        """
        if not self.initialized:
            return create_error_response(
                request.id,
                MCPErrorCode.INVALID_REQUEST,
                "Server not initialized"
            )
        
        print(f"[MCP Server] Shutdown requested by client: {self.client_info.name if self.client_info else 'unknown'}")
        
        # Mark as not initialized
        self.initialized = False
        
        # Clean up resources
        self.running = False
        
        return create_success_response(request.id, None)
    
    async def _handle_notification(self, notification: JSONRPCNotification, sender_id: Optional[str] = None):
        """
        Handle a JSON-RPC notification (no response expected)
        
        Args:
            notification: JSON-RPC notification
            sender_id: Optional sender ID
        """
        try:
            method = notification.method
            
            # Handle MCP lifecycle notifications
            if method == "notifications/exit":
                print(f"[MCP Server] Exit notification received from {sender_id or 'unknown'}")
                self.initialized = False
                self.running = False
                return
            
            if method.startswith("notification/"):
                # Custom notification format: notification/{event}
                event = method.replace("notification/", "")
                data = notification.params or {}
                
                # Broadcast to all agents
                for agent_id, handler in self.agents.items():
                    if agent_id != sender_id:
                        try:
                            if asyncio.iscoroutinefunction(handler):
                                await handler("notification", {"event": event, "data": data}, sender_id or "unknown")
                            else:
                                handler("notification", {"event": event, "data": data}, sender_id or "unknown")
                        except Exception as e:
                            print(f"[MCP Server] Error notifying agent {agent_id}: {e}")
        
        except Exception as e:
            print(f"[MCP Server] Error handling notification: {e}")
    
    async def send_request(
        self,
        sender: str,
        receiver: str,
        method: str,
        params: Dict[str, Any],
        timeout: float = 30.0
    ) -> Dict[str, Any]:
        """
        Send a request to an agent (backward compatibility method)
        
        Args:
            sender: ID of the sending agent
            receiver: ID of the receiving agent
            method: Method name to call
            params: Parameters for the method
            timeout: Maximum time to wait for response
            
        Returns:
            Result from the agent
        """
        # Create JSON-RPC request
        request_id = str(uuid.uuid4())
        request = JSONRPCRequest(
            id=request_id,
            method=f"agent/{receiver}/{method}",
            params=params
        )
        
        # Create future to wait for response
        future = asyncio.Future()
        self.pending_requests[request_id] = future
        
        # Handle the request
        response_str = await self.handle_message(json.dumps(request.to_dict()), sender)
        
        if response_str:
            response_data = json.loads(response_str)
            response = JSONRPCResponse(**response_data)
            
            if response.error:
                raise Exception(f"Request failed: {response.error.get('message', 'Unknown error')}")
            
            # Set result in future
            if request_id in self.pending_requests:
                future.set_result(response.result)
                del self.pending_requests[request_id]
            
            return response.result.get("result") if isinstance(response.result, dict) else response.result
        
        # If no response, wait for async response
        try:
            result = await asyncio.wait_for(future, timeout=timeout)
            return result
        except asyncio.TimeoutError:
            if request_id in self.pending_requests:
                del self.pending_requests[request_id]
            raise Exception(f"Request timeout after {timeout} seconds")
    
    async def send_notification(self, sender: str, event: str, data: Dict[str, Any]):
        """
        Send a notification (backward compatibility method)
        
        Args:
            sender: ID of the sending agent
            event: Event name
            data: Event data
        """
        notification = JSONRPCNotification(
            method=f"notification/{event}",
            params=data
        )
        
        await self._handle_notification(notification, sender)
    
    def unregister_agent(self, agent_id: str):
        """Unregister an agent from the server"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            print(f"[MCP Server] Agent {agent_id} unregistered")

