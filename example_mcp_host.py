"""
Example: Using MCP Host Architecture
Author: Jinghang Sun
Student ID: 12583592

This example demonstrates the official MCP Host architecture where:
- Host can connect to multiple independent MCP servers
- Each server has a dedicated client connection
- One-to-one relationship: one client ↔ one server
"""

import asyncio
from mcp import MCPHost, MCPServerV2, MCPTool
from mcp.tool_registry import register_agent_tools


# Example: Simulate different MCP servers
async def example_sentry_server():
    """Example: Connect to a Sentry MCP server"""
    host = MCPHost(name="vs-code-host")
    
    # Connect to Sentry MCP server
    sentry_client = host.connect_server(
        server_id="sentry",
        server_name="sentry-mcp-server"
    )
    
    # Register tools on Sentry server
    sentry_server = host.get_server("sentry")
    
    # Example tool: Get Sentry issues
    def get_sentry_issues(arguments, sender_id):
        return {
            "issues": [
                {"id": 1, "title": "Error in API", "status": "open"},
                {"id": 2, "title": "Performance issue", "status": "resolved"}
            ]
        }
    
    sentry_tool = MCPTool(
        name="sentry/get_issues",
        description="Get Sentry issues",
        inputSchema={
            "type": "object",
            "properties": {
                "project": {"type": "string"},
                "status": {"type": "string"}
            }
        }
    )
    sentry_server.register_tool(sentry_tool, get_sentry_issues)
    
    # Use the client
    issues = await sentry_client.call_tool("sentry/get_issues", {
        "project": "my-project",
        "status": "open"
    })
    print(f"Sentry issues: {issues}")
    
    return host


async def example_filesystem_server():
    """Example: Connect to a Filesystem MCP server"""
    host = MCPHost(name="vs-code-host")
    
    # Connect to Filesystem MCP server
    fs_client = host.connect_server(
        server_id="filesystem",
        server_name="filesystem-mcp-server"
    )
    
    # Register tools on Filesystem server
    fs_server = host.get_server("filesystem")
    
    # Example tool: Read file
    def read_file(arguments, sender_id):
        file_path = arguments.get("path", "")
        try:
            with open(file_path, 'r') as f:
                return {"content": f.read(), "path": file_path}
        except Exception as e:
            return {"error": str(e)}
    
    fs_tool = MCPTool(
        name="filesystem/read_file",
        description="Read a file from the filesystem",
        inputSchema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path"}
            },
            "required": ["path"]
        }
    )
    fs_server.register_tool(fs_tool, read_file)
    
    # Use the client
    file_content = await fs_client.call_tool("filesystem/read_file", {
        "path": "requirements.txt"
    })
    print(f"File content: {file_content}")
    
    return host


async def example_multiple_servers():
    """Example: Host connecting to multiple servers (official architecture)"""
    host = MCPHost(name="vs-code-host")
    
    # Connect to Sentry server
    sentry_client = host.connect_server(
        server_id="sentry",
        server_name="sentry-mcp-server"
    )
    
    # Connect to Filesystem server
    fs_client = host.connect_server(
        server_id="filesystem",
        server_name="filesystem-mcp-server"
    )
    
    # Connect to another server (e.g., Database server)
    db_client = host.connect_server(
        server_id="database",
        server_name="database-mcp-server"
    )
    
    # List all connected servers
    servers = host.list_servers()
    print(f"Connected servers: {servers}")
    # Output: ['sentry', 'filesystem', 'database']
    
    # Each server has its own dedicated client
    print(f"Sentry client: {sentry_client}")
    print(f"Filesystem client: {fs_client}")
    print(f"Database client: {db_client}")
    
    # One-to-one relationship: one client ↔ one server
    assert sentry_client.server == host.get_server("sentry")
    assert fs_client.server == host.get_server("filesystem")
    assert db_client.server == host.get_server("database")
    
    # Disconnect from a server
    host.disconnect_server("database")
    print(f"After disconnect: {host.list_servers()}")
    # Output: ['sentry', 'filesystem']
    
    return host


async def example_multi_agent_with_host():
    """Example: Using MCP Host with multi-agent system"""
    from mcp import MultiAgentMCPAdapter
    
    # Create adapter
    adapter = MultiAgentMCPAdapter()
    
    # Create dedicated server for each agent (official architecture)
    planner_client = adapter.create_agent_server("planner_agent")
    code_client = adapter.create_agent_server("code_agent")
    test_client = adapter.create_agent_server("test_agent")
    
    # Each agent has its own server and client
    print(f"Planner server: {adapter.host.get_server('agent-planner_agent')}")
    print(f"Code server: {adapter.host.get_server('agent-code_agent')}")
    print(f"Test server: {adapter.host.get_server('agent-test_agent')}")
    
    # List all servers managed by host
    servers = adapter.host.list_servers()
    print(f"All agent servers: {servers}")
    # Output: ['agent-planner_agent', 'agent-code_agent', 'agent-test_agent']
    
    return adapter


async def main():
    """Run all examples"""
    print("=" * 60)
    print("Example 1: Single Server (Sentry)")
    print("=" * 60)
    await example_sentry_server()
    
    print("\n" + "=" * 60)
    print("Example 2: Single Server (Filesystem)")
    print("=" * 60)
    await example_filesystem_server()
    
    print("\n" + "=" * 60)
    print("Example 3: Multiple Servers (Official Architecture)")
    print("=" * 60)
    await example_multiple_servers()
    
    print("\n" + "=" * 60)
    print("Example 4: Multi-Agent with Host")
    print("=" * 60)
    await example_multi_agent_with_host()
    
    print("\n" + "=" * 60)
    print("All examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

