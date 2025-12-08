"""
Sentry MCP Server
Author: Jinghang Sun
Student ID: 12583592

External MCP server that provides Sentry error tracking operations.
Agents can use this server to get error information through MCP.
"""

from mcp.server_v2 import MCPServerV2
from mcp.protocol_v2 import MCPTool
from typing import Dict, Any
from datetime import datetime, timedelta


class SentryMCPServer:
    """
    Sentry MCP Server - provides error tracking operations
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize Sentry MCP Server
        
        Args:
            api_key: Sentry API key (optional for demo)
        """
        self.server = MCPServerV2(name="sentry-mcp-server")
        self.api_key = api_key
        self._register_tools()
    
    def _register_tools(self):
        """Register Sentry tools"""
        
        # Tool: Get issues
        async def get_issues_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            project = arguments.get("project", "default")
            status = arguments.get("status", "unresolved")
            limit = arguments.get("limit", 10)
            
            # Mock data for demonstration
            # In real implementation, this would call Sentry API
            issues = [
                {
                    "id": f"ISSUE-{i}",
                    "title": f"Error in {project} - Issue {i}",
                    "status": "unresolved" if i % 2 == 0 else "resolved",
                    "count": i * 10,
                    "last_seen": (datetime.now() - timedelta(hours=i)).isoformat(),
                    "level": "error" if i % 3 == 0 else "warning"
                }
                for i in range(1, limit + 1)
            ]
            
            # Filter by status
            if status != "all":
                issues = [issue for issue in issues if issue["status"] == status]
            
            return {
                "success": True,
                "project": project,
                "issues": issues[:limit],
                "total": len(issues)
            }
        
        get_issues_tool = MCPTool(
            name="sentry/get_issues",
            description="Get Sentry issues for a project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project": {
                        "type": "string",
                        "description": "Project name"
                    },
                    "status": {
                        "type": "string",
                        "description": "Filter by status (unresolved, resolved, all)",
                        "enum": ["unresolved", "resolved", "all"],
                        "default": "unresolved"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of issues to return",
                        "default": 10
                    }
                }
            }
        )
        self.server.register_tool(get_issues_tool, get_issues_handler)
        
        # Tool: Get issue details
        async def get_issue_details_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            issue_id = arguments.get("issue_id", "")
            
            # Mock data for demonstration
            return {
                "success": True,
                "issue": {
                    "id": issue_id,
                    "title": f"Error in {issue_id}",
                    "status": "unresolved",
                    "count": 42,
                    "first_seen": (datetime.now() - timedelta(days=7)).isoformat(),
                    "last_seen": datetime.now().isoformat(),
                    "level": "error",
                    "message": "TypeError: Cannot read property 'x' of undefined",
                    "stacktrace": [
                        {"file": "app.js", "line": 42, "function": "processData"},
                        {"file": "app.js", "line": 15, "function": "main"}
                    ]
                }
            }
        
        get_issue_details_tool = MCPTool(
            name="sentry/get_issue_details",
            description="Get detailed information about a specific issue",
            inputSchema={
                "type": "object",
                "properties": {
                    "issue_id": {
                        "type": "string",
                        "description": "Issue ID"
                    }
                },
                "required": ["issue_id"]
            }
        )
        self.server.register_tool(get_issue_details_tool, get_issue_details_handler)
    
    def get_server(self) -> MCPServerV2:
        """Get the MCP server instance"""
        return self.server

