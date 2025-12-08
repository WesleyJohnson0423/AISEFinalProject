"""
Agent Message Protocol (Legacy - moved to agent_messaging/)
Author: Jinghang Sun
Student ID: 12583592

DEPRECATED: This module has been moved to agent_messaging/protocol.py
Please use: from agent_messaging import AgentMessage, AgentRequest, AgentResponse

This module was originally named "MCP Protocol" but it's actually for
agent-to-agent communication, not MCP (Model Context Protocol).
MCP is used for agents to access external tools, not for agent communication.
"""

from typing import Any, Dict, Optional, List
from enum import Enum
from pydantic import BaseModel
from datetime import datetime


class MessageType(str, Enum):
    """Message types in MCP protocol"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


class AgentRole(str, Enum):
    """Roles of agents in the system"""
    COORDINATOR = "coordinator"
    CODE_GENERATOR = "code_generator"
    TEST_GENERATOR = "test_generator"
    REVIEWER = "reviewer"


class MCPMessage(BaseModel):
    """Base MCP message structure"""
    message_id: str
    timestamp: datetime
    message_type: MessageType
    sender: str
    receiver: Optional[str] = None
    content: Dict[str, Any]
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class MCPRequest(BaseModel):
    """MCP Request message"""
    message_id: str
    timestamp: datetime
    sender: str
    receiver: str
    method: str  # e.g., "generate_code", "generate_test", "review_code"
    params: Dict[str, Any]
    
    def to_mcp_message(self) -> MCPMessage:
        """Convert to MCPMessage format"""
        return MCPMessage(
            message_id=self.message_id,
            timestamp=self.timestamp,
            message_type=MessageType.REQUEST,
            sender=self.sender,
            receiver=self.receiver,
            content={
                "method": self.method,
                "params": self.params
            }
        )


class MCPResponse(BaseModel):
    """MCP Response message"""
    message_id: str
    timestamp: datetime
    sender: str
    receiver: str
    request_id: str  # ID of the original request
    result: Optional[Any] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_mcp_message(self) -> MCPMessage:
        """Convert to MCPMessage format"""
        return MCPMessage(
            message_id=self.message_id,
            timestamp=self.timestamp,
            message_type=MessageType.RESPONSE if not self.error else MessageType.ERROR,
            sender=self.sender,
            receiver=self.receiver,
            content={
                "request_id": self.request_id,
                "result": self.result,
                "error": self.error,
                "metadata": self.metadata or {}
            }
        )


class MCPNotification(BaseModel):
    """MCP Notification message (one-way communication)"""
    message_id: str
    timestamp: datetime
    sender: str
    event: str  # e.g., "task_completed", "error_occurred"
    data: Dict[str, Any]
    
    def to_mcp_message(self) -> MCPMessage:
        """Convert to MCPMessage format"""
        return MCPMessage(
            message_id=self.message_id,
            timestamp=self.timestamp,
            message_type=MessageType.NOTIFICATION,
            sender=self.sender,
            content={
                "event": self.event,
                "data": self.data
            }
        )

