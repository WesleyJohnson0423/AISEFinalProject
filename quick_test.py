"""
快速测试脚本 - 测试Prompt存储和代码生成
"""

import asyncio
from mcp.multi_agent_mcp_manager import MultiAgentMCPManager
from utils.prompt_storage import PromptStorage
from agent_messaging.server import AgentMessageServer
from agent_messaging.client import AgentMessageClient
from agents.coordinator import CoordinatorAgent
from agents.planner_agent import PlannerAgent
from agents.code_agent import CodeAgent
from agents.test_agent import TestAgent
from agents.verifier_agent import VerifierAgent
from utils.llm_client import LLMClient
from tracking.usage_tracker import UsageTracker


async def quick_test():
    """快速测试：Prompt存储 + 代码生成"""
    
    print("=" * 60)
    print("快速测试：Prompt存储 + 代码生成")
    print("=" * 60)
    
    # 1. 初始化MCP Manager
    print("\n[1] 初始化MCP Manager...")
    mcp_manager = MultiAgentMCPManager()
    await mcp_manager.initialize_all_servers()
    mcp_access = mcp_manager.get_mcp_access()
    print("✓ MCP Manager初始化完成")
    
    # 2. 初始化Prompt Storage
    print("\n[2] 初始化Prompt Storage...")
    prompt_storage = PromptStorage(mcp_access)
    await prompt_storage._ensure_table_exists()
    
    # 检查默认prompt
    default_prompt = await prompt_storage.get_prompt_by_project_name("Daily Routine Tracker")
    if default_prompt:
        print(f"✓ 找到默认prompt: {default_prompt.get('project_name')}")
        print(f"  - 描述: {default_prompt.get('description')[:50]}...")
        print(f"  - 需求数量: {len(default_prompt.get('requirements', []))}")
    else:
        print("⚠ 默认prompt不存在，正在创建...")
        await prompt_storage.initialize_default_prompt()
        print("✓ 默认prompt已创建")
    
    # 3. 初始化Agent系统
    print("\n[3] 初始化Agent系统...")
    usage_tracker = UsageTracker()
    message_server = AgentMessageServer()
    
    # 创建LLM客户端
    coordinator_llm = LLMClient(usage_tracker=usage_tracker, agent_id="coordinator")
    
    # 创建消息客户端
    coordinator_msg = AgentMessageClient("coordinator", message_server)
    
    # 创建Coordinator
    coordinator = CoordinatorAgent(
        agent_id="coordinator",
        message_client=coordinator_msg,
        mcp_access=mcp_access,
        llm_client=coordinator_llm,
        usage_tracker=usage_tracker
    )
    print("✓ Coordinator Agent创建完成")
    
    # 4. 测试代码生成（使用默认prompt）
    print("\n[4] 测试代码生成（使用默认Daily Routine Tracker prompt）...")
    
    if default_prompt:
        description = default_prompt.get('description', '')
        requirements = default_prompt.get('requirements', [])
        project_name = default_prompt.get('project_name', 'Daily Routine Tracker')
        
        print(f"  项目名称: {project_name}")
        print(f"  描述: {description[:80]}...")
        print(f"  需求数量: {len(requirements)}")
        
        try:
            result = await coordinator.generate_application(
                description=description,
                requirements=requirements,
                project_name=project_name
            )
            
            if result.get('status') == 'success':
                print("✓ 代码生成成功！")
                print(f"  - 生成的文件数: {len(result.get('code', {}).get('files', {}))}")
                print(f"  - 测试文件数: {len(result.get('tests', {}).get('test_files', {}))}")
                
                # 验证prompt是否已保存
                saved_prompt = await prompt_storage.get_prompt_by_project_name(project_name)
                if saved_prompt:
                    print(f"✓ Prompt已保存到数据库 (ID: {saved_prompt.get('id')})")
            else:
                print(f"✗ 代码生成失败: {result}")
        except Exception as e:
            print(f"✗ 代码生成出错: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("⚠ 无法获取默认prompt，跳过代码生成测试")
    
    # 5. 查看所有保存的prompt
    print("\n[5] 查看所有保存的prompt...")
    all_prompts = await prompt_storage.get_all_prompts(limit=10)
    print(f"✓ 共找到 {len(all_prompts)} 个prompt:")
    for prompt in all_prompts:
        print(f"  - {prompt.get('project_name')} (ID: {prompt.get('id')}, 创建于: {prompt.get('created_at')})")
    
    print("\n" + "=" * 60)
    print("快速测试完成！")
    print("=" * 60)
    print("\n💡 提示：")
    print("  - 查看生成的代码: generated_code/")
    print("  - 查看生成的测试: generated_tests/")
    print("  - 查看数据库: data/database.db")
    print("  - 启动UI: streamlit run ui/web_ui.py")


if __name__ == "__main__":
    asyncio.run(quick_test())

