"""
Example: Agents Using External MCP Tools
Author: Jinghang Sun
Student ID: 12583592

This example demonstrates how agents use external MCP tools through the MCP Host.
"""

import asyncio
from typing import Dict, Any
from mcp.multi_agent_mcp_manager import MultiAgentMCPManager
from agents.base_agent_v2 import BaseAgentV2
from utils.llm_client import LLMClient
from tracking.usage_tracker import UsageTracker


class PlannerAgentV2(BaseAgentV2):
    """Planner Agent that uses external MCP tools"""
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute planning task using external tools"""
        
        # Read existing project files to understand context
        try:
            requirements_file = await self.read_file("requirements.txt")
            print(f"[Planner] Read requirements: {requirements_file.get('success', False)}")
        except Exception as e:
            print(f"[Planner] Error reading file: {e}")
        
        # Query database for project history
        try:
            history = await self.query_database(
                "SELECT * FROM projects ORDER BY created_at DESC LIMIT 5",
                []
            )
            print(f"[Planner] Queried project history: {history.get('success', False)}")
        except Exception as e:
            print(f"[Planner] Error querying database: {e}")
        
        # Get Sentry issues to understand problems
        try:
            issues = await self.get_sentry_issues("my-project", status="unresolved")
            print(f"[Planner] Found {len(issues.get('issues', []))} unresolved issues")
        except Exception as e:
            print(f"[Planner] Error getting Sentry issues: {e}")
        
        return {
            "status": "success",
            "plan": "Generated plan using external tools"
        }


class CodeAgentV2(BaseAgentV2):
    """Code Agent that uses external MCP tools"""
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute code generation task using external tools"""
        
        # Read reference code from GitHub
        try:
            github_code = await self.get_github_file(
                owner="example",
                repo="reference-project",
                path="src/main.py"
            )
            print(f"[Code Agent] Retrieved reference code from GitHub")
        except Exception as e:
            print(f"[Code Agent] Error getting GitHub file: {e}")
        
        # Write generated code to filesystem
        try:
            write_result = await self.write_file(
                path="generated_code/main.py",
                content="# Generated code\nprint('Hello, World!')"
            )
            print(f"[Code Agent] Wrote code file: {write_result.get('success', False)}")
        except Exception as e:
            print(f"[Code Agent] Error writing file: {e}")
        
        return {
            "status": "success",
            "code": "Generated code using external tools"
        }


class TestAgentV2(BaseAgentV2):
    """Test Agent that uses external MCP tools"""
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute test generation task using external tools"""
        
        # Read code to test
        try:
            code_file = await self.read_file("generated_code/main.py")
            print(f"[Test Agent] Read code file: {code_file.get('success', False)}")
        except Exception as e:
            print(f"[Test Agent] Error reading file: {e}")
        
        # Check for similar test patterns in GitHub
        try:
            test_patterns = await self.call_external_tool(
                "github",
                "github/search_code",
                {
                    "query": "def test_",
                    "owner": "example",
                    "repo": "test-patterns"
                }
            )
            print(f"[Test Agent] Found test patterns: {test_patterns.get('total', 0)}")
        except Exception as e:
            print(f"[Test Agent] Error searching GitHub: {e}")
        
        # Write test file
        try:
            write_result = await self.write_file(
                path="generated_tests/test_main.py",
                content="# Generated tests\nimport pytest\n\ndef test_main():\n    assert True"
            )
            print(f"[Test Agent] Wrote test file: {write_result.get('success', False)}")
        except Exception as e:
            print(f"[Test Agent] Error writing test file: {e}")
        
        return {
            "status": "success",
            "tests": "Generated tests using external tools"
        }


async def main():
    """Demonstrate agents using external MCP tools"""
    
    print("=" * 60)
    print("Multi-Agent System with External MCP Tools")
    print("=" * 60)
    
    # Initialize MCP Manager (connects to all external servers)
    print("\n[1] Initializing MCP Manager...")
    mcp_manager = MultiAgentMCPManager()
    
    # List all connected external servers
    servers = mcp_manager.list_external_servers()
    print(f"Connected external servers: {servers}")
    # Output: ['filesystem', 'database', 'sentry', 'github']
    
    # List all available tools
    print("\n[2] Listing all external tools...")
    all_tools = await mcp_manager.list_all_tools()
    for server_id, tools in all_tools.items():
        print(f"  {server_id}: {len(tools)} tools")
    
    # Create MCP access for agents
    mcp_access = mcp_manager.get_mcp_access()
    
    # Create LLM clients
    usage_tracker = UsageTracker()
    planner_llm = LLMClient(usage_tracker=usage_tracker, agent_id="planner_agent")
    code_llm = LLMClient(usage_tracker=usage_tracker, agent_id="code_agent")
    test_llm = LLMClient(usage_tracker=usage_tracker, agent_id="test_agent")
    
    # Create agents with external MCP access
    print("\n[3] Creating agents with external MCP access...")
    planner_agent = PlannerAgentV2(
        agent_id="planner_agent",
        mcp_access=mcp_access,
        llm_client=planner_llm,
        usage_tracker=usage_tracker
    )
    
    code_agent = CodeAgentV2(
        agent_id="code_agent",
        mcp_access=mcp_access,
        llm_client=code_llm,
        usage_tracker=usage_tracker
    )
    
    test_agent = TestAgentV2(
        agent_id="test_agent",
        mcp_access=mcp_access,
        llm_client=test_llm,
        usage_tracker=usage_tracker
    )
    
    # Execute tasks using external tools
    print("\n[4] Executing agent tasks with external MCP tools...")
    print("\n--- Planner Agent ---")
    await planner_agent.execute_task({"task": "plan"})
    
    print("\n--- Code Agent ---")
    await code_agent.execute_task({"task": "generate_code"})
    
    print("\n--- Test Agent ---")
    await test_agent.execute_task({"task": "generate_tests"})
    
    print("\n" + "=" * 60)
    print("All agents completed tasks using external MCP tools!")
    print("=" * 60)
    
    # Architecture summary
    print("\nArchitecture:")
    print("  Multi-Agent System")
    print("  │")
    print("  ├── Planner Agent ──┐")
    print("  ├── Code Agent ────┼──> All access external tools via MCP Host")
    print("  └── Test Agent ────┘")
    print("                      │")
    print("                      ├── MCP Client → Filesystem Server")
    print("                      ├── MCP Client → Database Server")
    print("                      ├── MCP Client → Sentry Server")
    print("                      └── MCP Client → GitHub Server")


if __name__ == "__main__":
    asyncio.run(main())

