"""
Test Prompt Storage Functionality
"""

import asyncio
from mcp.multi_agent_mcp_manager import MultiAgentMCPManager
from utils.prompt_storage import PromptStorage


async def test_prompt_storage():
    """Test prompt storage functionality"""
    
    print("=" * 60)
    print("Testing Prompt Storage")
    print("=" * 60)
    
    # Initialize MCP Manager
    print("\n[1] Initializing MCP Manager...")
    mcp_manager = MultiAgentMCPManager()
    
    # Initialize all MCP servers (lifecycle management)
    print("[1.1] Initializing MCP server connections...")
    await mcp_manager.initialize_all_servers()
    
    mcp_access = mcp_manager.get_mcp_access()
    print("✓ MCP Manager initialized")
    
    # Initialize Prompt Storage
    print("\n[2] Initializing Prompt Storage...")
    prompt_storage = PromptStorage(mcp_access)
    await prompt_storage._ensure_table_exists()
    print("✓ Prompt Storage initialized")
    
    # Initialize default prompt
    print("\n[3] Initializing default Daily Routine Tracker prompt...")
    default_prompt = await prompt_storage.initialize_default_prompt()
    if default_prompt:
        print(f"✓ Default prompt initialized: {default_prompt.get('project_name')}")
    else:
        print("⚠ Default prompt may already exist or failed to create")
    
    # Test saving a new prompt
    print("\n[4] Testing save_prompt...")
    save_result = await prompt_storage.save_prompt(
        project_name="Test Project",
        description="A test application",
        requirements=["Req1", "Req2", "Req3"],
        notes="Test prompt"
    )
    if save_result.get('success'):
        print("✓ Prompt saved successfully")
    else:
        print(f"✗ Failed to save prompt: {save_result.get('error')}")
    
    # Test getting all prompts
    print("\n[5] Testing get_all_prompts...")
    all_prompts = await prompt_storage.get_all_prompts(limit=10)
    print(f"✓ Found {len(all_prompts)} prompt(s)")
    for prompt in all_prompts:
        print(f"  - {prompt.get('project_name')} (ID: {prompt.get('id')})")
    
    # Test getting prompt by project name
    print("\n[6] Testing get_prompt_by_project_name...")
    daily_routine_prompt = await prompt_storage.get_prompt_by_project_name("Daily Routine Tracker")
    if daily_routine_prompt:
        print(f"✓ Found Daily Routine Tracker prompt")
        print(f"  Description: {daily_routine_prompt.get('description')[:50]}...")
        print(f"  Requirements: {len(daily_routine_prompt.get('requirements', []))} items")
    else:
        print("✗ Daily Routine Tracker prompt not found")
    
    print("\n" + "=" * 60)
    print("Prompt Storage Test Completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_prompt_storage())

