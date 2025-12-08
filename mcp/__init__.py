"""
MCP (Model Context Protocol) Module - Official Standard Implementation
Author: Jinghang Sun
Student ID: 12583592

This module provides the Model Context Protocol implementation
following the official standard (JSON-RPC 2.0 based).
Reference: https://modelcontextprotocol.io
"""

# Official MCP Standard Implementation (V2)
from .server_v2 import MCPServerV2
from .client_v2 import MCPClientV2
from .host import MCPHost
from .multi_agent_adapter import MultiAgentMCPAdapter
from .protocol_v2 import (
    JSONRPCRequest,
    JSONRPCResponse,
    JSONRPCNotification,
    MCPTool,
    MCPResource,
    MCPPrompt,
    MCPErrorCode,
    MCPServerCapabilities,
    MCPClientCapabilities,
    MCPServerInfo,
    MCPClientInfo
)

# Backward compatibility exports (use V2 internally)
from .compat import MCPServer, MCPClient, initialize_mcp_server_with_tools, register_project_resources

# Note: The old mcp/server.py and mcp/client.py were for agent-to-agent communication.
# They have been moved to agent_messaging/ with clearer naming.
# For agent communication, use: from agent_messaging import AgentMessageServer, AgentMessageClient
# For MCP (external tool access), use the V2 classes below.

__all__ = [
    # Official MCP Standard (V2) - for external tool access
    'MCPServerV2', 'MCPClientV2', 'MCPHost', 'MultiAgentMCPAdapter',
    'JSONRPCRequest', 'JSONRPCResponse', 'JSONRPCNotification',
    'MCPTool', 'MCPResource', 'MCPPrompt', 'MCPErrorCode',
    'MCPServerCapabilities', 'MCPClientCapabilities',
    'MCPServerInfo', 'MCPClientInfo',
    # Backward compatibility (for MCP external tools)
    'MCPServer', 'MCPClient',
    'initialize_mcp_server_with_tools', 'register_project_resources'
]

