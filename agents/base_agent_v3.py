"""
Base Agent Class V3 - Combined Agent Messaging + MCP Access
Author: Jinghang Sun
Student ID: 12583592

This module defines the base class for agents that support both:
- Agent-to-agent communication (via AgentMessageClient)
- External MCP tool access (via AgentMCPAccess)
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from agent_messaging.client import AgentMessageClient
from mcp.agent_mcp_access import AgentMCPAccess
from utils.llm_client import LLMClient
from tracking.usage_tracker import UsageTracker


class BaseAgentV3(ABC):
    """
    Base class for agents with full capabilities:
    - Agent-to-agent communication (AgentMessageClient)
    - External MCP tool access (AgentMCPAccess)
    - LLM integration (LLMClient)
    
    Architecture:
    ┌─────────────────────────────────────────┐
    │              BaseAgentV3                 │
    │  ┌─────────────────┐ ┌────────────────┐ │
    │  │ AgentMessaging  │ │   MCP Access   │ │
    │  │ (Agent ↔ Agent) │ │ (External Tools)│ │
    │  └────────┬────────┘ └───────┬────────┘ │
    └───────────┼──────────────────┼──────────┘
                │                  │
                ▼                  ▼
         Other Agents      Filesystem/DB/APIs
    """
    
    def __init__(
        self,
        agent_id: str,
        message_client: AgentMessageClient,
        mcp_access: AgentMCPAccess,
        llm_client: LLMClient,
        usage_tracker: Optional[UsageTracker] = None
    ):
        """
        Initialize the agent with both messaging and MCP capabilities
        
        Args:
            agent_id: Unique identifier for this agent
            message_client: Client for agent-to-agent communication
            mcp_access: Access layer for external MCP tools
            llm_client: LLM client for generating content
            usage_tracker: Optional usage tracker
        """
        self.agent_id = agent_id
        self.message_client = message_client
        self.mcp_access = mcp_access
        self.llm_client = llm_client
        self.usage_tracker = usage_tracker
        
        # Register with message server for agent communication
        self.message_client.register(self.handle_message)
    
    # ========== Agent-to-Agent Communication (from BaseAgent) ==========
    
    async def handle_message(
        self,
        method: str,
        params: Dict[str, Any],
        sender: str
    ) -> Any:
        """Handle incoming agent messages"""
        try:
            print(f"[{self.agent_id}] Handling message: method={method}, sender={sender}")
            
            if method == "notification":
                await self.handle_notification(params.get("event"), params.get("data", {}), sender)
                return {"status": "notification_handled"}
            
            handler_name = f"handle_{method}"
            if hasattr(self, handler_name):
                handler = getattr(self, handler_name)
                if callable(handler):
                    return await handler(params, sender)
            
            available = [n.replace("handle_", "") for n in dir(self) 
                        if n.startswith("handle_") and callable(getattr(self, n))]
            raise ValueError(f"Unknown method: {method}. Available: {available}")
        except Exception as e:
            import traceback
            print(f"[{self.agent_id}] ERROR: {e}\n{traceback.format_exc()}")
            raise
    
    async def handle_notification(self, event: str, data: Dict[str, Any], sender: str):
        """Handle incoming notifications (override in subclass)"""
        pass
    
    async def send_request(self, receiver: str, method: str, params: Dict[str, Any]) -> Any:
        """Send a request to another agent"""
        response = await self.message_client.send_request(receiver, method, params)
        if response.error:
            raise Exception(f"Request failed: {response.error}")
        return response.result
    
    async def send_notification(self, event: str, data: Dict[str, Any]):
        """Send a notification to all agents"""
        await self.message_client.send_notification(event, data)
    
    # ========== External MCP Tool Access (from BaseAgentV2) ==========
    
    async def call_external_tool(
        self,
        server_id: str,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Any:
        """Call a tool on an external MCP server"""
        return await self.mcp_access.call_external_tool(server_id, tool_name, arguments)
    
    async def read_file(self, path: str) -> Dict[str, Any]:
        """Read a file through filesystem MCP server"""
        return await self.mcp_access.read_file(path)
    
    async def write_file(self, path: str, content: str) -> Dict[str, Any]:
        """Write a file through filesystem MCP server"""
        return await self.mcp_access.write_file(path, content)
    
    async def list_directory(self, path: str) -> Dict[str, Any]:
        """List directory contents through filesystem MCP server"""
        return await self.mcp_access.call_external_tool(
            "filesystem", "filesystem/list_directory", {"path": path}
        )
    
    async def create_directory(self, path: str) -> Dict[str, Any]:
        """Create directory through filesystem MCP server"""
        # Note: MCP filesystem server may not have create_directory, 
        # but we can use write_file to create parent directories
        # For now, we'll use a simple approach
        try:
            return await self.mcp_access.call_external_tool(
                "filesystem", "filesystem/create_directory", {"path": path}
            )
        except:
            # Fallback: directory will be created when writing files
            return {"status": "directory_will_be_created"}
    
    async def query_database(self, query: str, params: List[str] = None) -> Dict[str, Any]:
        """Execute a database query through database MCP server"""
        return await self.mcp_access.query_database(query, params)
    
    async def get_sentry_issues(self, project: str, status: str = "unresolved") -> Dict[str, Any]:
        """Get Sentry issues through Sentry MCP server"""
        return await self.mcp_access.get_sentry_issues(project, status)
    
    async def get_github_file(self, owner: str, repo: str, path: str) -> Dict[str, Any]:
        """Get file from GitHub through GitHub MCP server"""
        return await self.mcp_access.get_github_file(owner, repo, path)
    
    # ========== Abstract Methods ==========
    
    @abstractmethod
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent's main task (must be implemented by subclasses)"""
        pass
    
    # ========== Cleanup ==========
    
    def cleanup(self):
        """Clean up resources"""
        self.message_client.unregister()

