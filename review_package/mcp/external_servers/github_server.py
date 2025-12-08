"""
GitHub MCP Server
Author: Jinghang Sun
Student ID: 12583592

External MCP server that provides GitHub operations.
Agents can use this server to access code repositories through MCP.
"""

from mcp.server_v2 import MCPServerV2
from mcp.protocol_v2 import MCPTool
from typing import Dict, Any


class GitHubMCPServer:
    """
    GitHub MCP Server - provides GitHub repository operations
    """
    
    def __init__(self, token: str = None):
        """
        Initialize GitHub MCP Server
        
        Args:
            token: GitHub API token (optional for demo)
        """
        self.server = MCPServerV2(name="github-mcp-server")
        self.token = token
        self._register_tools()
    
    def _register_tools(self):
        """Register GitHub tools"""
        
        # Tool: Get file content
        async def get_file_content_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            owner = arguments.get("owner", "")
            repo = arguments.get("repo", "")
            path = arguments.get("path", "")
            ref = arguments.get("ref", "main")
            
            # Mock data for demonstration
            # In real implementation, this would call GitHub API
            return {
                "success": True,
                "owner": owner,
                "repo": repo,
                "path": path,
                "ref": ref,
                "content": f"# Mock content for {owner}/{repo}/{path}\n# This would be fetched from GitHub API",
                "size": 1024,
                "encoding": "utf-8"
            }
        
        get_file_tool = MCPTool(
            name="github/get_file",
            description="Get file content from a GitHub repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "owner": {
                        "type": "string",
                        "description": "Repository owner"
                    },
                    "repo": {
                        "type": "string",
                        "description": "Repository name"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path in repository"
                    },
                    "ref": {
                        "type": "string",
                        "description": "Branch or commit SHA",
                        "default": "main"
                    }
                },
                "required": ["owner", "repo", "path"]
            }
        )
        self.server.register_tool(get_file_tool, get_file_content_handler)
        
        # Tool: Search code
        async def search_code_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            query = arguments.get("query", "")
            owner = arguments.get("owner", "")
            repo = arguments.get("repo", "")
            
            # Mock data for demonstration
            results = [
                {
                    "path": f"src/file{i}.py",
                    "line": i * 10,
                    "content": f"# {query} found here"
                }
                for i in range(1, 4)
            ]
            
            return {
                "success": True,
                "query": query,
                "owner": owner,
                "repo": repo,
                "results": results,
                "total": len(results)
            }
        
        search_code_tool = MCPTool(
            name="github/search_code",
            description="Search code in a GitHub repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    },
                    "owner": {
                        "type": "string",
                        "description": "Repository owner"
                    },
                    "repo": {
                        "type": "string",
                        "description": "Repository name"
                    }
                },
                "required": ["query", "owner", "repo"]
            }
        )
        self.server.register_tool(search_code_tool, search_code_handler)
        
        # Tool: List repository files
        async def list_files_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            owner = arguments.get("owner", "")
            repo = arguments.get("repo", "")
            path = arguments.get("path", "")
            ref = arguments.get("ref", "main")
            
            # Mock data for demonstration
            files = [
                {"name": "README.md", "type": "file", "size": 1024},
                {"name": "src", "type": "directory"},
                {"name": "tests", "type": "directory"},
                {"name": "requirements.txt", "type": "file", "size": 512}
            ]
            
            return {
                "success": True,
                "owner": owner,
                "repo": repo,
                "path": path or "/",
                "ref": ref,
                "files": files
            }
        
        list_files_tool = MCPTool(
            name="github/list_files",
            description="List files in a GitHub repository directory",
            inputSchema={
                "type": "object",
                "properties": {
                    "owner": {
                        "type": "string",
                        "description": "Repository owner"
                    },
                    "repo": {
                        "type": "string",
                        "description": "Repository name"
                    },
                    "path": {
                        "type": "string",
                        "description": "Directory path (default: root)",
                        "default": ""
                    },
                    "ref": {
                        "type": "string",
                        "description": "Branch or commit SHA",
                        "default": "main"
                    }
                },
                "required": ["owner", "repo"]
            }
        )
        self.server.register_tool(list_files_tool, list_files_handler)
    
    def get_server(self) -> MCPServerV2:
        """Get the MCP server instance"""
        return self.server

