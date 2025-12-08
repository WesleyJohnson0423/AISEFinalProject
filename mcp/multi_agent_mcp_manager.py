"""
Multi-Agent MCP Manager
Author: Jinghang Sun
Student ID: 12583592

This module manages the MCP Host and external servers for the multi-agent system.
All agents access external tools through this manager.
"""

from typing import Dict, Any, Optional
from .host import MCPHost
from .agent_mcp_access import AgentMCPAccess
from .external_servers import (
    FilesystemMCPServer,
    DatabaseMCPServer,
    SentryMCPServer,
    GitHubMCPServer
)


class MultiAgentMCPManager:
    """
    Manager for multi-agent system MCP architecture.
    
    Architecture:
    - Host manages connections to external MCP servers
    - All agents access external tools through the Host
    - Each external server provides specific tools/resources
    """
    
    def __init__(self):
        """Initialize Multi-Agent MCP Manager"""
        self.host = MCPHost(name="multi-agent-system-host")
        self.external_servers: Dict[str, Any] = {}
        self._initialize_external_servers()
    
    def _initialize_external_servers(self):
        """Initialize and connect all external MCP servers"""
        
        # Filesystem Server
        fs_server = FilesystemMCPServer(base_path=".")
        fs_client = self.host.connect_server(
            server_id="filesystem",
            server=fs_server.get_server()
        )
        self.external_servers["filesystem"] = fs_server
        print("[MCP Manager] Connected to Filesystem MCP Server")
        
        # Database Server
        db_server = DatabaseMCPServer(db_path="data/database.db")
        db_client = self.host.connect_server(
            server_id="database",
            server=db_server.get_server()
        )
        self.external_servers["database"] = db_server
        print("[MCP Manager] Connected to Database MCP Server")
        
        # Sentry Server
        sentry_server = SentryMCPServer()
        sentry_client = self.host.connect_server(
            server_id="sentry",
            server=sentry_server.get_server()
        )
        self.external_servers["sentry"] = sentry_server
        print("[MCP Manager] Connected to Sentry MCP Server")
        
        # GitHub Server
        github_server = GitHubMCPServer()
        github_client = self.host.connect_server(
            server_id="github",
            server=github_server.get_server()
        )
        self.external_servers["github"] = github_server
        print("[MCP Manager] Connected to GitHub MCP Server")
        
        print(f"[MCP Manager] All external servers connected: {self.host.list_servers()}")
    
    async def initialize_all_servers(self):
        """
        Initialize all MCP server connections (lifecycle management)
        Must be called before using MCP tools
        """
        for server_id in self.host.list_servers():
            try:
                await self.host.initialize_server(server_id)
                print(f"[MCP Manager] Initialized server: {server_id}")
            except Exception as e:
                print(f"[MCP Manager] Warning: Failed to initialize {server_id}: {e}")
    
    def get_mcp_access(self) -> AgentMCPAccess:
        """
        Get MCP access layer for agents
        
        Returns:
            AgentMCPAccess instance
        """
        return AgentMCPAccess(self.host)
    
    def get_host(self) -> MCPHost:
        """
        Get the MCP Host instance
        
        Returns:
            MCPHost instance
        """
        return self.host
    
    def list_external_servers(self) -> list:
        """
        List all connected external servers
        
        Returns:
            List of server identifiers
        """
        return self.host.list_servers()
    
    async def list_all_tools(self) -> Dict[str, list]:
        """
        List all tools from all external servers
        
        Returns:
            Dictionary mapping server_id to list of tools
        """
        return await self.host.get_all_tools()

