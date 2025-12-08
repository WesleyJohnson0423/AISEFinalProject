"""
MCP Host Implementation - Official Architecture
Author: Jinghang Sun
Student ID: 12583592

This module implements the MCP Host that manages connections to multiple MCP servers.
Following the official MCP architecture where:
- Host can connect to multiple independent MCP servers
- Each server connection has a dedicated client
- One-to-one relationship: one client ↔ one server
"""

from typing import Dict, Optional, Any, List
from .server_v2 import MCPServerV2
from .client_v2 import MCPClientV2


class MCPHost:
    """
    MCP Host that manages connections to multiple MCP servers.
    
    Following official MCP architecture:
    - Host acts as the application (like VS Code)
    - Can connect to multiple independent MCP servers
    - Each server has a dedicated client connection
    """
    
    def __init__(self, name: str = "mcp-host"):
        """
        Initialize MCP Host
        
        Args:
            name: Host name
        """
        self.name = name
        self.servers: Dict[str, MCPServerV2] = {}
        self.clients: Dict[str, MCPClientV2] = {}
        self.server_configs: Dict[str, Dict[str, Any]] = {}
    
    def connect_server(
        self,
        server_id: str,
        server: Optional[MCPServerV2] = None,
        server_name: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ) -> MCPClientV2:
        """
        Connect to an MCP server and create a dedicated client
        
        Args:
            server_id: Unique identifier for this server connection
            server: Existing MCP server instance (if None, creates new)
            server_name: Name for the server (if creating new)
            config: Optional server configuration
            
        Returns:
            MCPClientV2 instance for this server connection
            
        Example:
            # Connect to Sentry MCP server
            sentry_client = host.connect_server(
                "sentry",
                server_name="sentry-mcp-server"
            )
            
            # Connect to Filesystem MCP server
            fs_client = host.connect_server(
                "filesystem",
                server_name="filesystem-mcp-server"
            )
        """
        if server_id in self.servers:
            raise ValueError(f"Server '{server_id}' is already connected")
        
        # Create server if not provided
        if server is None:
            server = MCPServerV2(name=server_name or f"{server_id}-server")
        
        # Store server
        self.servers[server_id] = server
        self.server_configs[server_id] = config or {}
        
        # Create dedicated client for this server
        client = MCPClientV2(
            agent_id=f"host-{server_id}", 
            server=server,
            client_name=f"{self.name}-client",
            client_version="1.0.0"
        )
        self.clients[server_id] = client
        
        # Initialize client connection (lifecycle management)
        # Note: This is done asynchronously, but we store the client for later use
        print(f"[MCP Host] Connected to server '{server_id}' (name: {server.name})")
        return client
    
    async def initialize_server(self, server_id: str) -> Dict[str, Any]:
        """
        Initialize connection to a specific server (lifecycle management)
        
        Args:
            server_id: Server identifier
            
        Returns:
            Server initialization response
        """
        if server_id not in self.clients:
            raise ValueError(f"Server '{server_id}' is not connected")
        
        client = self.clients[server_id]
        return await client.initialize()
    
    async def shutdown_server(self, server_id: str):
        """
        Shutdown connection to a specific server (lifecycle management)
        
        Args:
            server_id: Server identifier
        """
        if server_id not in self.clients:
            raise ValueError(f"Server '{server_id}' is not connected")
        
        client = self.clients[server_id]
        await client.shutdown()
        await client.exit()
    
    def disconnect_server(self, server_id: str):
        """
        Disconnect from an MCP server
        
        Args:
            server_id: Server identifier to disconnect
        """
        if server_id not in self.servers:
            raise ValueError(f"Server '{server_id}' is not connected")
        
        # Unregister client
        if server_id in self.clients:
            self.clients[server_id].unregister()
            del self.clients[server_id]
        
        # Remove server
        del self.servers[server_id]
        if server_id in self.server_configs:
            del self.server_configs[server_id]
        
        print(f"[MCP Host] Disconnected from server '{server_id}'")
    
    def get_client(self, server_id: str) -> MCPClientV2:
        """
        Get the client for a specific server
        
        Args:
            server_id: Server identifier
            
        Returns:
            MCPClientV2 instance for this server
        """
        if server_id not in self.clients:
            raise ValueError(f"Server '{server_id}' is not connected")
        return self.clients[server_id]
    
    def get_server(self, server_id: str) -> MCPServerV2:
        """
        Get a specific server instance
        
        Args:
            server_id: Server identifier
            
        Returns:
            MCPServerV2 instance
        """
        if server_id not in self.servers:
            raise ValueError(f"Server '{server_id}' is not connected")
        return self.servers[server_id]
    
    def list_servers(self) -> List[str]:
        """
        List all connected server IDs
        
        Returns:
            List of server identifiers
        """
        return list(self.servers.keys())
    
    def has_server(self, server_id: str) -> bool:
        """
        Check if a server is connected
        
        Args:
            server_id: Server identifier
            
        Returns:
            True if server is connected
        """
        return server_id in self.servers
    
    async def call_tool(self, server_id: str, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """
        Call a tool on a specific server
        
        Args:
            server_id: Server identifier
            tool_name: Tool name to call
            arguments: Tool arguments
            
        Returns:
            Tool execution result
        """
        client = self.get_client(server_id)
        return await client.call_tool(tool_name, arguments)
    
    async def list_tools(self, server_id: str) -> List[Dict[str, Any]]:
        """
        List tools available on a specific server
        
        Args:
            server_id: Server identifier
            
        Returns:
            List of tool definitions
        """
        client = self.get_client(server_id)
        return await client.list_tools()
    
    async def list_resources(self, server_id: str) -> List[Dict[str, Any]]:
        """
        List resources available on a specific server
        
        Args:
            server_id: Server identifier
            
        Returns:
            List of resource definitions
        """
        client = self.get_client(server_id)
        return await client.list_resources()
    
    async def get_all_tools(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all tools from all connected servers
        
        Returns:
            Dictionary mapping server_id to list of tools
        """
        all_tools = {}
        for server_id in self.servers.keys():
            try:
                tools = await self.list_tools(server_id)
                all_tools[server_id] = tools
            except Exception as e:
                print(f"[MCP Host] Error getting tools from '{server_id}': {e}")
                all_tools[server_id] = []
        return all_tools

