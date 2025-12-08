"""
MCP Tool Registry
Author: Jinghang Sun
Student ID: 12583592

This module registers Agent methods as MCP Tools following the official standard.
"""

from typing import Dict, Any, Callable
from .protocol_v2 import MCPTool, MCPResource
from .server_v2 import MCPServerV2


def register_agent_tools(server: MCPServerV2, agent_id: str, agent_instance: Any):
    """
    Register all agent methods as MCP Tools
    
    Args:
        server: MCP server instance
        agent_id: Agent identifier
        agent_instance: Agent instance with methods to register
    """
    # Define tool schemas for each agent type
    tool_schemas = {
        "planner_agent": [
            {
                "name": f"{agent_id}/create_plan",
                "description": "Create a development plan based on requirements",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string", "description": "Software description"},
                        "requirements": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of requirements"
                        }
                    },
                    "required": ["description", "requirements"]
                }
            }
        ],
        "code_agent": [
            {
                "name": f"{agent_id}/generate_code",
                "description": "Generate executable code based on requirements and plan",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string", "description": "Software description"},
                        "requirements": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of requirements"
                        },
                        "project_name": {"type": "string", "description": "Project name"},
                        "plan": {
                            "type": "object",
                            "description": "Development plan from planner agent"
                        }
                    },
                    "required": ["description", "requirements", "project_name"]
                }
            }
        ],
        "test_agent": [
            {
                "name": f"{agent_id}/generate_tests",
                "description": "Generate test cases for the generated code",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "code": {"type": "string", "description": "Generated code"},
                        "project_name": {"type": "string", "description": "Project name"},
                        "description": {"type": "string", "description": "Software description"},
                        "requirements": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of requirements"
                        }
                    },
                    "required": ["code", "project_name"]
                }
            }
        ],
        "verifier_agent": [
            {
                "name": f"{agent_id}/verify_code",
                "description": "Verify generated code and tests",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "code": {"type": "string", "description": "Generated code"},
                        "tests": {"type": "string", "description": "Generated test code"},
                        "project_name": {"type": "string", "description": "Project name"}
                    },
                    "required": ["code", "tests", "project_name"]
                }
            }
        ],
        "coordinator": [
            {
                "name": f"{agent_id}/generate_application",
                "description": "Coordinate the full application generation workflow",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string", "description": "Software description"},
                        "requirements": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of requirements"
                        },
                        "project_name": {"type": "string", "description": "Project name"}
                    },
                    "required": ["description", "requirements", "project_name"]
                }
            }
        ]
    }
    
    # Get tool schemas for this agent
    schemas = tool_schemas.get(agent_id, [])
    
    # Register each tool
    for schema in schemas:
        tool = MCPTool(
            name=schema["name"],
            description=schema["description"],
            inputSchema=schema["inputSchema"]
        )
        
        # Create handler wrapper
        def create_handler(method_name: str):
            async def handler(arguments: Dict[str, Any], sender_id: str) -> Any:
                # Extract method name from tool name (e.g., "code_agent/generate_code" -> "generate_code")
                method = method_name.split("/")[-1]
                # Call agent's handle method
                if hasattr(agent_instance, f"handle_{method}"):
                    handler_method = getattr(agent_instance, f"handle_{method}")
                    if asyncio.iscoroutinefunction(handler_method):
                        return await handler_method(arguments, sender_id)
                    else:
                        return handler_method(arguments, sender_id)
                else:
                    raise ValueError(f"Method handle_{method} not found on agent {agent_id}")
            return handler
        
        import asyncio
        handler = create_handler(schema["name"])
        server.register_tool(tool, handler)


def register_generated_resources(server: MCPServerV2, project_name: str, base_path: str = "generated_code"):
    """
    Register generated code files as MCP Resources
    
    Args:
        server: MCP server instance
        project_name: Name of the generated project
        base_path: Base path for generated code
    """
    import os
    
    project_path = os.path.join(base_path, project_name)
    
    if not os.path.exists(project_path):
        return
    
    # Register main files as resources
    resource_files = [
        ("main.py", "Main application entry point"),
        ("README.md", "Project documentation"),
        ("requirements.txt", "Python dependencies")
    ]
    
    for filename, description in resource_files:
        file_path = os.path.join(project_path, filename)
        if os.path.exists(file_path):
            resource = MCPResource(
                uri=f"file://{os.path.abspath(file_path)}",
                name=f"{project_name}/{filename}",
                description=description,
                mimeType="text/x-python" if filename.endswith(".py") else "text/markdown" if filename.endswith(".md") else "text/plain"
            )
            server.register_resource(resource)

