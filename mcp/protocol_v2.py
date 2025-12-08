"""
MCP Protocol Definition - Official Standard Implementation
Author: Jinghang Sun
Student ID: 12583592

This module implements the official Model Context Protocol (MCP) standard
based on JSON-RPC 2.0 specification.
Reference: https://modelcontextprotocol.io
"""

import json
import uuid
from typing import Any, Dict, Optional, List, Union
from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime


class JSONRPCVersion(str, Enum):
    """JSON-RPC version"""
    VERSION_2_0 = "2.0"


class MCPMessageType(str, Enum):
    """MCP message types"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


class JSONRPCRequest(BaseModel):
    """
    JSON-RPC 2.0 Request format
    Reference: https://www.jsonrpc.org/specification
    """
    jsonrpc: str = Field(default=JSONRPCVersion.VERSION_2_0, alias="jsonrpc")
    id: Optional[Union[str, int]] = None
    method: str
    params: Optional[Dict[str, Any]] = None
    
    class Config:
        populate_by_name = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = {
            "jsonrpc": self.jsonrpc,
            "method": self.method
        }
        if self.id is not None:
            result["id"] = self.id
        if self.params is not None:
            result["params"] = self.params
        return result


class JSONRPCResponse(BaseModel):
    """
    JSON-RPC 2.0 Response format
    """
    jsonrpc: str = Field(default=JSONRPCVersion.VERSION_2_0, alias="jsonrpc")
    id: Optional[Union[str, int]] = None
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    
    class Config:
        populate_by_name = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = {"jsonrpc": self.jsonrpc}
        if self.id is not None:
            result["id"] = self.id
        if self.result is not None:
            result["result"] = self.result
        if self.error is not None:
            result["error"] = self.error
        return result


class JSONRPCNotification(BaseModel):
    """
    JSON-RPC 2.0 Notification format (no response expected)
    """
    jsonrpc: str = Field(default=JSONRPCVersion.VERSION_2_0, alias="jsonrpc")
    method: str
    params: Optional[Dict[str, Any]] = None
    
    class Config:
        populate_by_name = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        result = {
            "jsonrpc": self.jsonrpc,
            "method": self.method
        }
        if self.params is not None:
            result["params"] = self.params
        return result


class MCPTool(BaseModel):
    """
    MCP Tool definition
    Represents a callable function/tool that can be invoked via MCP
    """
    name: str
    description: str
    inputSchema: Dict[str, Any]  # JSON Schema for input parameters


class MCPResource(BaseModel):
    """
    MCP Resource definition
    Represents a resource (file, database, etc.) that can be accessed via MCP
    """
    uri: str
    name: str
    description: Optional[str] = None
    mimeType: Optional[str] = None


class MCPPrompt(BaseModel):
    """
    MCP Prompt definition
    Represents a reusable prompt template
    """
    name: str
    description: str
    arguments: Optional[List[Dict[str, Any]]] = None  # Prompt arguments


class MCPServerCapabilities(BaseModel):
    """
    MCP Server Capabilities
    Declares what capabilities the server supports
    """
    tools: Optional[Dict[str, Any]] = Field(default_factory=dict)
    resources: Optional[Dict[str, Any]] = Field(default_factory=dict)
    prompts: Optional[Dict[str, Any]] = Field(default_factory=dict)


class MCPClientCapabilities(BaseModel):
    """
    MCP Client Capabilities
    Declares what capabilities the client supports
    """
    tools: Optional[Dict[str, Any]] = Field(default_factory=dict)
    resources: Optional[Dict[str, Any]] = Field(default_factory=dict)
    prompts: Optional[Dict[str, Any]] = Field(default_factory=dict)


class MCPServerInfo(BaseModel):
    """
    MCP Server Information
    """
    name: str
    version: str


class MCPClientInfo(BaseModel):
    """
    MCP Client Information
    """
    name: str
    version: str


class MCPErrorCode(int, Enum):
    """MCP error codes"""
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603
    SERVER_ERROR = -32000


def create_error_response(request_id: Optional[Union[str, int]], error_code: MCPErrorCode, message: str, data: Optional[Any] = None) -> JSONRPCResponse:
    """
    Create a JSON-RPC error response
    
    Args:
        request_id: ID of the original request
        error_code: Error code
        message: Error message
        data: Optional error data
        
    Returns:
        JSONRPCResponse with error
    """
    error = {
        "code": error_code.value,
        "message": message
    }
    if data is not None:
        error["data"] = data
    
    return JSONRPCResponse(
        jsonrpc=JSONRPCVersion.VERSION_2_0,
        id=request_id,
        error=error
    )


def create_success_response(request_id: Optional[Union[str, int]], result: Any) -> JSONRPCResponse:
    """
    Create a JSON-RPC success response
    
    Args:
        request_id: ID of the original request
        result: Result data
        
    Returns:
        JSONRPCResponse with result
    """
    return JSONRPCResponse(
        jsonrpc=JSONRPCVersion.VERSION_2_0,
        id=request_id,
        result=result
    )


def parse_jsonrpc_message(message_str: str) -> Union[JSONRPCRequest, JSONRPCNotification]:
    """
    Parse a JSON-RPC message string
    
    Args:
        message_str: JSON string of the message
        
    Returns:
        Parsed JSON-RPC request or notification
    """
    try:
        data = json.loads(message_str)
        
        if "id" in data:
            # It's a request (has id)
            return JSONRPCRequest(**data)
        else:
            # It's a notification (no id)
            return JSONRPCNotification(**data)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}")
    except Exception as e:
        raise ValueError(f"Invalid JSON-RPC message: {e}")

