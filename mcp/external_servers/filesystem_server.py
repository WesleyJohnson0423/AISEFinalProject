"""
Filesystem MCP Server
Author: Jinghang Sun
Student ID: 12583592

External MCP server that provides filesystem operations.
Agents can use this server to read/write files through MCP.
"""

from mcp.server_v2 import MCPServerV2
from mcp.protocol_v2 import MCPTool, MCPResource
import os
from typing import Dict, Any


class FilesystemMCPServer:
    """
    Filesystem MCP Server - provides file operations
    """
    
    def __init__(self, base_path: str = "."):
        """
        Initialize Filesystem MCP Server
        
        Args:
            base_path: Base path for file operations
        """
        self.server = MCPServerV2(name="filesystem-mcp-server")
        self.base_path = os.path.abspath(base_path)
        self._register_tools()
        self._register_resources()
    
    def _register_tools(self):
        """Register filesystem tools"""
        
        # Tool: Read file
        async def read_file_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            file_path = arguments.get("path", "")
            full_path = os.path.join(self.base_path, file_path) if not os.path.isabs(file_path) else file_path
            
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                return {
                    "success": True,
                    "content": content,
                    "path": full_path
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e),
                    "path": full_path
                }
        
        read_file_tool = MCPTool(
            name="filesystem/read_file",
            description="Read a file from the filesystem",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "File path (relative to base_path or absolute)"
                    }
                },
                "required": ["path"]
            }
        )
        self.server.register_tool(read_file_tool, read_file_handler)
        
        # Tool: Write file
        async def write_file_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            file_path = arguments.get("path", "")
            content = arguments.get("content", "")
            full_path = os.path.join(self.base_path, file_path) if not os.path.isabs(file_path) else file_path
            
            try:
                # Create directory if needed
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return {
                    "success": True,
                    "path": full_path,
                    "bytes_written": len(content.encode('utf-8'))
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e),
                    "path": full_path
                }
        
        write_file_tool = MCPTool(
            name="filesystem/write_file",
            description="Write content to a file",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "File path"
                    },
                    "content": {
                        "type": "string",
                        "description": "File content to write"
                    }
                },
                "required": ["path", "content"]
            }
        )
        self.server.register_tool(write_file_tool, write_file_handler)
        
        # Tool: List directory
        async def list_directory_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            dir_path = arguments.get("path", ".")
            full_path = os.path.join(self.base_path, dir_path) if not os.path.isabs(dir_path) else dir_path
            
            try:
                items = []
                for item in os.listdir(full_path):
                    item_path = os.path.join(full_path, item)
                    items.append({
                        "name": item,
                        "path": item_path,
                        "type": "directory" if os.path.isdir(item_path) else "file",
                        "size": os.path.getsize(item_path) if os.path.isfile(item_path) else None
                    })
                return {
                    "success": True,
                    "path": full_path,
                    "items": items
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e),
                    "path": full_path
                }
        
        list_dir_tool = MCPTool(
            name="filesystem/list_directory",
            description="List files and directories",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Directory path (default: current directory)"
                    }
                }
            }
        )
        self.server.register_tool(list_dir_tool, list_directory_handler)
    
    def _register_resources(self):
        """Register filesystem resources"""
        # Resources can be registered here if needed
        pass
    
    def get_server(self) -> MCPServerV2:
        """Get the MCP server instance"""
        return self.server

