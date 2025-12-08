"""
MCP Compatibility Layer
Author: Jinghang Sun
Student ID: 12583592

This module provides backward compatibility between old and new MCP implementations.
Allows gradual migration to official MCP standard.
"""

from typing import Dict, Any, Optional
from .server_v2 import MCPServerV2
from .client_v2 import MCPClientV2
from .tool_registry import register_agent_tools, register_generated_resources


# Re-export for backward compatibility
MCPServer = MCPServerV2
MCPClient = MCPClientV2


def initialize_mcp_server_with_tools(server: MCPServerV2, agents: Dict[str, Any]):
    """
    Initialize MCP server and register all agent tools
    
    Args:
        server: MCP server instance
        agents: Dictionary of agent_id -> agent_instance
    """
    # Register each agent's methods as MCP Tools
    for agent_id, agent_instance in agents.items():
        register_agent_tools(server, agent_id, agent_instance)
    
    print(f"[MCP] Registered {len(agents)} agents as MCP Tools")


def register_project_resources(server: MCPServerV2, project_name: str):
    """
    Register generated project files as MCP Resources
    
    Args:
        server: MCP server instance
        project_name: Name of the generated project
    """
    register_generated_resources(server, project_name)

