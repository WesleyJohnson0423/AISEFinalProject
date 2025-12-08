"""
Agent Message Server (Legacy - moved to agent_messaging/)
Author: Jinghang Sun
Student ID: 12583592

DEPRECATED: This module has been moved to agent_messaging/server.py
Please use: from agent_messaging import AgentMessageServer

This module was originally named "MCP Server" but it's actually for
agent-to-agent communication, not MCP (Model Context Protocol).
MCP is used for agents to access external tools, not for agent communication.
"""

import asyncio
import uuid
from typing import Dict, Callable, Optional, Any
from datetime import datetime
from .protocol import MCPMessage, MCPRequest, MCPResponse, MessageType


class MCPServer:
    """
    MCP Server that manages message routing between agents
    """
    
    def __init__(self):
        self.agents: Dict[str, Callable] = {}
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.pending_requests: Dict[str, asyncio.Future] = {}
        self.running = False
    
    def register_agent(self, agent_id: str, handler: Callable):
        """
        Register an agent with the server
        
        Args:
            agent_id: Unique identifier for the agent
            handler: Callback function to handle messages for this agent
        """
        self.agents[agent_id] = handler
        print(f"Agent {agent_id} registered with MCP server")
    
    def unregister_agent(self, agent_id: str):
        """Unregister an agent from the server"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            print(f"Agent {agent_id} unregistered from MCP server")
    
    async def send_request(
        self,
        sender: str,
        receiver: str,
        method: str,
        params: Dict[str, Any],
        timeout: float = 30.0
    ) -> MCPResponse:
        """
        Send a request to another agent and wait for response
        
        Args:
            sender: ID of the sending agent
            receiver: ID of the receiving agent
            method: Method name to call
            params: Parameters for the method
            timeout: Maximum time to wait for response
            
        Returns:
            MCPResponse object with the result
        """
        request_id = str(uuid.uuid4())
        request = MCPRequest(
            message_id=request_id,
            timestamp=datetime.now(),
            sender=sender,
            receiver=receiver,
            method=method,
            params=params
        )
        
        # Create a future to wait for the response
        future = asyncio.Future()
        self.pending_requests[request_id] = future
        
        # Send the request
        await self._route_message(request.to_mcp_message())
        
        try:
            # Wait for response with timeout
            response = await asyncio.wait_for(future, timeout=timeout)
            return response
        except asyncio.TimeoutError:
            # Clean up and return error response
            del self.pending_requests[request_id]
            return MCPResponse(
                message_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                sender=receiver,
                receiver=sender,
                request_id=request_id,
                error=f"Request timeout after {timeout} seconds"
            )
    
    async def send_notification(
        self,
        sender: str,
        event: str,
        data: Dict[str, Any]
    ):
        """
        Send a notification (one-way message) to all agents
        
        Args:
            sender: ID of the sending agent
            event: Event name
            data: Event data
        """
        from .protocol import MCPNotification
        
        notification = MCPNotification(
            message_id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            sender=sender,
            event=event,
            data=data
        )
        
        await self._route_message(notification.to_mcp_message())
    
    async def _route_message(self, message: MCPMessage):
        """
        Route a message to the appropriate agent handler
        
        Args:
            message: MCP message to route
        """
        if message.message_type == MessageType.REQUEST:
            # Route request to receiver
            if message.receiver and message.receiver in self.agents:
                handler = self.agents[message.receiver]
                # Execute handler in background
                asyncio.create_task(self._handle_request(message, handler))
            else:
                print(f"[MCP Server] Warning: Agent {message.receiver} not found")
                print(f"[MCP Server] Available agents: {list(self.agents.keys())}")
        
        elif message.message_type == MessageType.RESPONSE:
            # Route response back to original requester
            request_id = message.content.get("request_id")
            if request_id and request_id in self.pending_requests:
                future = self.pending_requests[request_id]
                # Create response object
                response = MCPResponse(
                    message_id=message.message_id,
                    timestamp=message.timestamp,
                    sender=message.sender,
                    receiver=message.receiver or "",
                    request_id=request_id,
                    result=message.content.get("result"),
                    error=message.content.get("error"),
                    metadata=message.content.get("metadata")
                )
                future.set_result(response)
                del self.pending_requests[request_id]
        
        elif message.message_type == MessageType.NOTIFICATION:
            # Broadcast notification to all agents
            for agent_id, handler in self.agents.items():
                if agent_id != message.sender:
                    asyncio.create_task(self._handle_notification(message, handler))
    
    async def _handle_request(self, message: MCPMessage, handler: Callable):
        """Handle an incoming request"""
        try:
            method = message.content.get("method")
            params = message.content.get("params", {})
            
            print(f"[MCP Server] Handling request: {method} from {message.sender} to {message.receiver}")
            print(f"[MCP Server] Params: {params}")
            
            # Call the handler
            if asyncio.iscoroutinefunction(handler):
                result = await handler(method, params, message.sender)
            else:
                result = handler(method, params, message.sender)
            
            print(f"[MCP Server] Request {method} completed successfully")
            
            # Send response back
            response = MCPResponse(
                message_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                sender=message.receiver or "",
                receiver=message.sender,
                request_id=message.message_id,
                result=result
            )
            
            await self._route_message(response.to_mcp_message())
            
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"[MCP Server] ERROR handling request {message.content.get('method')}: {str(e)}")
            print(f"[MCP Server] Full traceback:\n{error_trace}")
            
            # Send error response
            error_response = MCPResponse(
                message_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                sender=message.receiver or "",
                receiver=message.sender,
                request_id=message.message_id,
                error=f"{str(e)}\n\nTraceback:\n{error_trace}"
            )
            await self._route_message(error_response.to_mcp_message())
    
    async def _handle_notification(self, message: MCPMessage, handler: Callable):
        """Handle an incoming notification"""
        try:
            event = message.content.get("event")
            data = message.content.get("data", {})
            
            # Call the handler if it accepts notifications
            if asyncio.iscoroutinefunction(handler):
                await handler("notification", {"event": event, "data": data}, message.sender)
            else:
                handler("notification", {"event": event, "data": data}, message.sender)
        except Exception as e:
            print(f"Error handling notification: {e}")

