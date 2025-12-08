"""
Base Agent Class V2 - with External MCP Access
Author: Jinghang Sun
Student ID: 12583592

This module defines the base class for agents that can access external MCP tools.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from mcp.agent_mcp_access import AgentMCPAccess
from utils.llm_client import LLMClient
from tracking.usage_tracker import UsageTracker


class BaseAgentV2(ABC):
    """
    Base class for agents that can access external MCP tools.
    
    Agents can use external MCP servers (Filesystem, Database, Sentry, GitHub)
    through the MCP Host architecture.
    """
    
    def __init__(
        self,
        agent_id: str,
        mcp_access: AgentMCPAccess,
        llm_client: LLMClient,
        usage_tracker: Optional[UsageTracker] = None
    ):
        """
        Initialize the agent with external MCP access
        
        Args:
            agent_id: Unique identifier for this agent
            mcp_access: Agent MCP Access layer for external tools
            llm_client: LLM client for generating content
            usage_tracker: Optional usage tracker
        """
        self.agent_id = agent_id
        self.mcp_access = mcp_access
        self.llm_client = llm_client
        self.usage_tracker = usage_tracker
    
    async def call_external_tool(
        self,
        server_id: str,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Any:
        """
        Call a tool on an external MCP server
        
        Args:
            server_id: External server identifier
            tool_name: Tool name to call
            arguments: Tool arguments
            
        Returns:
            Tool execution result
        """
        return await self.mcp_access.call_external_tool(server_id, tool_name, arguments)
    
    # Convenience methods for common external operations
    
    async def read_file(self, path: str) -> Dict[str, Any]:
        """Read a file through filesystem MCP server"""
        return await self.mcp_access.read_file(path)
    
    async def write_file(self, path: str, content: str) -> Dict[str, Any]:
        """Write a file through filesystem MCP server"""
        return await self.mcp_access.write_file(path, content)
    
    async def query_database(self, query: str, params: List[str] = None) -> Dict[str, Any]:
        """Execute a database query through database MCP server"""
        return await self.mcp_access.query_database(query, params)
    
    async def get_sentry_issues(self, project: str, status: str = "unresolved") -> Dict[str, Any]:
        """Get Sentry issues through Sentry MCP server"""
        return await self.mcp_access.get_sentry_issues(project, status)
    
    async def get_github_file(self, owner: str, repo: str, path: str) -> Dict[str, Any]:
        """Get file from GitHub through GitHub MCP server"""
        return await self.mcp_access.get_github_file(owner, repo, path)
    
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

