"""
MCP (Model Context Protocol) Module
Author: [Your Name]
Student ID: [Your Student ID]
"""

from .protocol import MCPMessage, MCPRequest, MCPResponse
from .server import MCPServer
from .client import MCPClient

__all__ = ['MCPMessage', 'MCPRequest', 'MCPResponse', 'MCPServer', 'MCPClient']

