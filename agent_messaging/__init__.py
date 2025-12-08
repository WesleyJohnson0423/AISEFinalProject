"""
Agent Messaging System
Author: Jinghang Sun
Student ID: 12583592

This module provides agent-to-agent communication functionality.
This is a separate system from MCP (Model Context Protocol).

Important:
- MCP is used for agents to access EXTERNAL TOOLS (filesystem, database, APIs)
- This messaging system is for AGENT-TO-AGENT communication
- Both systems can coexist and serve different purposes
"""

from .protocol import (
    AgentMessage,
    AgentRequest,
    AgentResponse,
    AgentNotification,
    MessageType,
    AgentRole
)
from .server import AgentMessageServer
from .client import AgentMessageClient

__all__ = [
    'AgentMessage',
    'AgentRequest',
    'AgentResponse',
    'AgentNotification',
    'MessageType',
    'AgentRole',
    'AgentMessageServer',
    'AgentMessageClient'
]

