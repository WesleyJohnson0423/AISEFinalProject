"""
Example: MCP Lifecycle Management and Capability Negotiation
Author: Jinghang Sun
Student ID: 12583592

Demonstrates the official MCP lifecycle: initialize, operate, shutdown
"""

import asyncio
from mcp import MCPServerV2, MCPClientV2, MCPTool, MCPHost


async def example_lifecycle():
    """Demonstrate MCP lifecycle management"""
    
    print("=" * 60)
    print("MCP Lifecycle Management Example")
    print("=" * 60)
    
    # Create server
    server = MCPServerV2(name="example-server", version="1.0.0")
    
    # Register a tool
    def hello_tool(arguments: dict, sender_id: str):
        name = arguments.get("name", "World")
        return f"Hello, {name}!"
    
    tool = MCPTool(
        name="hello",
        description="A simple hello tool",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Name to greet"}
            }
        }
    )
    server.register_tool(tool, hello_tool)
    
    # Create client
    client = MCPClientV2(
        agent_id="test-client",
        server=server,
        client_name="test-client",
        client_version="1.0.0"
    )
    
    print("\n[Step 1] Initializing connection...")
    try:
        # Initialize (lifecycle management)
        init_result = await client.initialize()
        print(f"✓ Initialization successful!")
        print(f"  Server: {init_result.get('serverInfo', {}).get('name', 'unknown')}")
        print(f"  Protocol Version: {init_result.get('protocolVersion', 'unknown')}")
        print(f"  Server Capabilities: {init_result.get('capabilities', {})}")
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        return
    
    print("\n[Step 2] Operating (calling tools)...")
    try:
        # List tools
        tools = await client.list_tools()
        print(f"✓ Available tools: {[t.get('name') for t in tools]}")
        
        # Call a tool
        result = await client.call_tool("hello", {"name": "MCP"})
        print(f"✓ Tool call result: {result}")
    except Exception as e:
        print(f"✗ Operation failed: {e}")
        return
    
    print("\n[Step 3] Shutting down...")
    try:
        # Shutdown
        await client.shutdown()
        print("✓ Shutdown successful")
        
        # Exit
        await client.exit()
        print("✓ Exit notification sent")
    except Exception as e:
        print(f"✗ Shutdown failed: {e}")
        return
    
    print("\n" + "=" * 60)
    print("Lifecycle management completed successfully!")
    print("=" * 60)


async def example_host_lifecycle():
    """Demonstrate MCP Host lifecycle management"""
    
    print("\n" + "=" * 60)
    print("MCP Host Lifecycle Management Example")
    print("=" * 60)
    
    # Create host
    host = MCPHost(name="example-host")
    
    # Create and connect server
    server = MCPServerV2(name="hosted-server", version="1.0.0")
    
    # Register a tool
    def add_tool(arguments: dict, sender_id: str):
        a = arguments.get("a", 0)
        b = arguments.get("b", 0)
        return a + b
    
    tool = MCPTool(
        name="add",
        description="Add two numbers",
        inputSchema={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"]
        }
    )
    server.register_tool(tool, add_tool)
    
    # Connect server
    client = host.connect_server("math-server", server=server)
    
    print("\n[Step 1] Initializing server connection...")
    try:
        init_result = await host.initialize_server("math-server")
        print(f"✓ Server initialized!")
        print(f"  Server: {init_result.get('serverInfo', {}).get('name', 'unknown')}")
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        return
    
    print("\n[Step 2] Operating...")
    try:
        result = await host.call_tool("math-server", "add", {"a": 5, "b": 3})
        print(f"✓ Tool call result: {result}")
    except Exception as e:
        print(f"✗ Operation failed: {e}")
        return
    
    print("\n[Step 3] Shutting down...")
    try:
        await host.shutdown_server("math-server")
        print("✓ Server shutdown successful")
    except Exception as e:
        print(f"✗ Shutdown failed: {e}")
        return
    
    print("\n" + "=" * 60)
    print("Host lifecycle management completed!")
    print("=" * 60)


if __name__ == "__main__":
    # Run examples
    asyncio.run(example_lifecycle())
    asyncio.run(example_host_lifecycle())

