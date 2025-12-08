"""
Agent MCP Access Layer
Author: Jinghang Sun
Student ID: 12583592

This module provides an access layer for agents to use external MCP tools.
Agents can call external MCP servers through the MCP Host.
"""

from typing import Dict, Any, Optional, List
from .host import MCPHost


class AgentMCPAccess:
    """
    Access layer for agents to use external MCP tools.
    
    Provides a unified interface for agents to:
    - Call tools on external MCP servers
    - List available tools from external servers
    - Access resources from external servers
    """
    
    def __init__(self, mcp_host: MCPHost):
        """
        Initialize Agent MCP Access
        
        Args:
            mcp_host: MCP Host instance that manages external server connections
        """
        self.host = mcp_host
    
    async def call_external_tool(
        self,
        server_id: str,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Any:
        """
        Call a tool on an external MCP server
        
        Args:
            server_id: External server identifier (e.g., "filesystem", "database")
            tool_name: Tool name to call
            arguments: Tool arguments
            
        Returns:
            Tool execution result
            
        Example:
            # Read a file through filesystem server
            result = await access.call_external_tool(
                "filesystem",
                "filesystem/read_file",
                {"path": "requirements.txt"}
            )
        """
        if not self.host.has_server(server_id):
            raise ValueError(f"External server '{server_id}' is not connected")
        
        client = self.host.get_client(server_id)
        return await client.call_tool(tool_name, arguments)
    
    async def list_external_tools(self, server_id: str) -> List[Dict[str, Any]]:
        """
        List tools available on an external server
        
        Args:
            server_id: External server identifier
            
        Returns:
            List of tool definitions
        """
        if not self.host.has_server(server_id):
            raise ValueError(f"External server '{server_id}' is not connected")
        
        client = self.host.get_client(server_id)
        return await client.list_tools()
    
    async def list_external_resources(self, server_id: str) -> List[Dict[str, Any]]:
        """
        List resources available on an external server
        
        Args:
            server_id: External server identifier
            
        Returns:
            List of resource definitions
        """
        if not self.host.has_server(server_id):
            raise ValueError(f"External server '{server_id}' is not connected")
        
        client = self.host.get_client(server_id)
        return await client.list_resources()
    
    async def get_all_external_tools(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all tools from all connected external servers
        
        Returns:
            Dictionary mapping server_id to list of tools
        """
        return await self.host.get_all_tools()
    
    def list_available_servers(self) -> List[str]:
        """
        List all available external servers
        
        Returns:
            List of server identifiers
        """
        return self.host.list_servers()
    
    # Convenience methods for common operations
    
    async def read_file(self, path: str) -> Dict[str, Any]:
        """
        Read a file through filesystem server
        
        Args:
            path: File path
            
        Returns:
            File content
        """
        return await self.call_external_tool(
            "filesystem",
            "filesystem/read_file",
            {"path": path}
        )
    
    async def write_file(self, path: str, content: str) -> Dict[str, Any]:
        """
        Write a file through filesystem server
        
        Args:
            path: File path
            content: File content
            
        Returns:
            Write result
        """
        return await self.call_external_tool(
            "filesystem",
            "filesystem/write_file",
            {"path": path, "content": content}
        )
    
    async def query_database(self, query: str, params: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Execute a database query
        
        Args:
            query: SQL query
            params: Query parameters
            
        Returns:
            Query result
        """
        return await self.call_external_tool(
            "database",
            "database/execute_query",
            {"query": query, "params": params or []}
        )
    
    async def get_sentry_issues(self, project: str, status: str = "unresolved") -> Dict[str, Any]:
        """
        Get Sentry issues
        
        Args:
            project: Project name
            status: Issue status filter
            
        Returns:
            Issues list
        """
        return await self.call_external_tool(
            "sentry",
            "sentry/get_issues",
            {"project": project, "status": status}
        )
    
    async def get_github_file(self, owner: str, repo: str, path: str) -> Dict[str, Any]:
        """
        Get file content from GitHub
        
        Args:
            owner: Repository owner
            repo: Repository name
            path: File path
            
        Returns:
            File content
        """
        return await self.call_external_tool(
            "github",
            "github/get_file",
            {"owner": owner, "repo": repo, "path": path}
        )

