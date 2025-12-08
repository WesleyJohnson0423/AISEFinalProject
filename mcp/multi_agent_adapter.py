"""
Multi-Agent System Adapter for MCP Host
Author: Jinghang Sun
Student ID: 12583592

This module provides an adapter to use MCP Host architecture with the existing
multi-agent system while maintaining backward compatibility.
"""

from typing import Dict, Any, Optional
from .host import MCPHost
from .server_v2 import MCPServerV2
from .client_v2 import MCPClientV2
from .tool_registry import register_agent_tools


class MultiAgentMCPAdapter:
    """
    Adapter to use MCP Host architecture with multi-agent system.
    
    This allows the multi-agent system to work with the official MCP Host architecture
    while maintaining backward compatibility with existing code.
    """
    
    def __init__(self, host: Optional[MCPHost] = None):
        """
        Initialize adapter
        
        Args:
            host: Optional MCP Host instance (creates new if None)
        """
        self.host = host or MCPHost(name="multi-agent-host")
        self.agent_servers: Dict[str, str] = {}  # agent_id -> server_id mapping
    
    def create_agent_server(
        self,
        agent_id: str,
        server_name: Optional[str] = None
    ) -> MCPClientV2:
        """
        Create a dedicated server for an agent and connect it to the host
        
        Args:
            agent_id: Agent identifier
            server_name: Optional server name
            
        Returns:
            MCPClientV2 instance for this agent
        """
        if agent_id in self.agent_servers:
            # Agent already has a server, return existing client
            server_id = self.agent_servers[agent_id]
            return self.host.get_client(server_id)
        
        # Create new server for this agent
        server_id = f"agent-{agent_id}"
        server = MCPServerV2(name=server_name or f"{agent_id}-server")
        
        # Connect to host
        client = self.host.connect_server(
            server_id=server_id,
            server=server,
            server_name=server_name or f"{agent_id}-server"
        )
        
        # Track mapping
        self.agent_servers[agent_id] = server_id
        
        return client
    
    def get_agent_client(self, agent_id: str) -> MCPClientV2:
        """
        Get the client for an agent's server
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            MCPClientV2 instance
        """
        if agent_id not in self.agent_servers:
            raise ValueError(f"Agent '{agent_id}' does not have a server. Call create_agent_server first.")
        
        server_id = self.agent_servers[agent_id]
        return self.host.get_client(server_id)
    
    def register_agent_tools(self, agent_id: str, agent_instance: Any):
        """
        Register an agent's methods as MCP Tools on its dedicated server
        
        Args:
            agent_id: Agent identifier
            agent_instance: Agent instance
        """
        if agent_id not in self.agent_servers:
            raise ValueError(f"Agent '{agent_id}' does not have a server. Call create_agent_server first.")
        
        server_id = self.agent_servers[agent_id]
        server = self.host.get_server(server_id)
        register_agent_tools(server, agent_id, agent_instance)
    
    def create_shared_server(
        self,
        server_id: str = "shared",
        server_name: str = "shared-agent-server"
    ) -> MCPServerV2:
        """
        Create a shared server for backward compatibility
        (all agents connect to the same server)
        
        Args:
            server_id: Server identifier
            server_name: Server name
            
        Returns:
            MCPServerV2 instance
        """
        if not self.host.has_server(server_id):
            self.host.connect_server(
                server_id=server_id,
                server_name=server_name
            )
        
        return self.host.get_server(server_id)
    
    def get_shared_client(self, agent_id: str, server_id: str = "shared") -> MCPClientV2:
        """
        Get a client connected to the shared server (backward compatibility)
        
        Args:
            agent_id: Agent identifier
            server_id: Shared server identifier
            
        Returns:
            MCPClientV2 instance
        """
        if not self.host.has_server(server_id):
            self.create_shared_server(server_id)
        
        # Create a client for this agent on the shared server
        server = self.host.get_server(server_id)
        client = MCPClientV2(agent_id=agent_id, server=server)
        return client

