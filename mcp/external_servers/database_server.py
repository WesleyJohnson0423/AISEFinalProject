"""
Database MCP Server
Author: Jinghang Sun
Student ID: 12583592

External MCP server that provides database operations.
Agents can use this server to query data through MCP.
"""

from mcp.server_v2 import MCPServerV2
from mcp.protocol_v2 import MCPTool
from typing import Dict, Any
import sqlite3
import json


class DatabaseMCPServer:
    """
    Database MCP Server - provides database operations
    """
    
    def __init__(self, db_path: str = "data/database.db"):
        """
        Initialize Database MCP Server
        
        Args:
            db_path: Path to SQLite database file
        """
        self.server = MCPServerV2(name="database-mcp-server")
        self.db_path = db_path
        
        # Ensure data directory exists
        import os
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        
        self._register_tools()
    
    def _register_tools(self):
        """Register database tools"""
        
        # Tool: Execute query
        async def execute_query_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            query = arguments.get("query", "")
            params = arguments.get("params", [])
            
            try:
                conn = sqlite3.connect(self.db_path)
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute(query, params)
                
                if query.strip().upper().startswith("SELECT"):
                    rows = cursor.fetchall()
                    result = [dict(row) for row in rows]
                else:
                    conn.commit()
                    result = {"rows_affected": cursor.rowcount}
                
                conn.close()
                
                return {
                    "success": True,
                    "result": result
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e)
                }
        
        execute_query_tool = MCPTool(
            name="database/execute_query",
            description="Execute a SQL query on the database",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "SQL query to execute"
                    },
                    "params": {
                        "type": "array",
                        "description": "Query parameters",
                        "items": {"type": "string"}
                    }
                },
                "required": ["query"]
            }
        )
        self.server.register_tool(execute_query_tool, execute_query_handler)
        
        # Tool: Get table schema
        async def get_schema_handler(arguments: Dict[str, Any], sender_id: str) -> Dict[str, Any]:
            table_name = arguments.get("table_name", "")
            
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                
                schema = {
                    "table": table_name,
                    "columns": [
                        {
                            "name": col[1],
                            "type": col[2],
                            "not_null": bool(col[3]),
                            "default": col[4],
                            "primary_key": bool(col[5])
                        }
                        for col in columns
                    ]
                }
                
                conn.close()
                
                return {
                    "success": True,
                    "schema": schema
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e)
                }
        
        get_schema_tool = MCPTool(
            name="database/get_schema",
            description="Get schema information for a table",
            inputSchema={
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "Name of the table"
                    }
                },
                "required": ["table_name"]
            }
        )
        self.server.register_tool(get_schema_tool, get_schema_handler)
    
    def get_server(self) -> MCPServerV2:
        """Get the MCP server instance"""
        return self.server

