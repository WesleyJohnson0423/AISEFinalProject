"""
Example Usage Script
Author: Jinghang Sun
Student ID: 12583592

This script demonstrates how to use the AI Coder system programmatically.
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent_messaging.server import AgentMessageServer
from agent_messaging.client import AgentMessageClient
from agents.code_agent import CodeAgent
from agents.test_agent import TestAgent
from agents.coordinator import CoordinatorAgent
from agents.planner_agent import PlannerAgent
from agents.verifier_agent import VerifierAgent
from utils.llm_client import LLMClient
from tracking.usage_tracker import UsageTracker
from mcp.multi_agent_mcp_manager import MultiAgentMCPManager


async def main():
    """Example usage of the AI Coder system"""
    
    print("Initializing AI Coder system...")
    
    # Create usage tracker
    usage_tracker = UsageTracker()
    
    # Create message server for agent-to-agent communication
    message_server = AgentMessageServer()
    
    # Initialize MCP Manager for external tool access
    print("Initializing MCP Manager...")
    mcp_manager = MultiAgentMCPManager()
    
    # Initialize all MCP servers (lifecycle management)
    print("Initializing MCP server connections...")
    await mcp_manager.initialize_all_servers()
    
    mcp_access = mcp_manager.get_mcp_access()
    print("MCP Manager initialized")
    
    # Create LLM clients
    planner_llm = LLMClient(usage_tracker=usage_tracker, agent_id="planner_agent")
    code_llm = LLMClient(usage_tracker=usage_tracker, agent_id="code_agent")
    test_llm = LLMClient(usage_tracker=usage_tracker, agent_id="test_agent")
    verifier_llm = LLMClient(usage_tracker=usage_tracker, agent_id="verifier_agent")
    coordinator_llm = LLMClient(usage_tracker=usage_tracker, agent_id="coordinator")
    
    # Create message clients for agent-to-agent communication
    planner_msg = AgentMessageClient("planner_agent", message_server)
    code_msg = AgentMessageClient("code_agent", message_server)
    test_msg = AgentMessageClient("test_agent", message_server)
    verifier_msg = AgentMessageClient("verifier_agent", message_server)
    coordinator_msg = AgentMessageClient("coordinator", message_server)
    
    # Create agents (using BaseAgentV3 with MCP access)
    planner_agent = PlannerAgent(
        agent_id="planner_agent",
        message_client=planner_msg,
        mcp_access=mcp_access,
        llm_client=planner_llm,
        usage_tracker=usage_tracker
    )
    
    code_agent = CodeAgent(
        agent_id="code_agent",
        message_client=code_msg,
        mcp_access=mcp_access,
        llm_client=code_llm,
        usage_tracker=usage_tracker
    )
    
    test_agent = TestAgent(
        agent_id="test_agent",
        message_client=test_msg,
        mcp_access=mcp_access,
        llm_client=test_llm,
        usage_tracker=usage_tracker
    )
    
    verifier_agent = VerifierAgent(
        agent_id="verifier_agent",
        message_client=verifier_msg,
        mcp_access=mcp_access,
        llm_client=verifier_llm,
        usage_tracker=usage_tracker
    )
    
    coordinator = CoordinatorAgent(
        agent_id="coordinator",
        message_client=coordinator_msg,
        mcp_access=mcp_access,
        llm_client=coordinator_llm,
        usage_tracker=usage_tracker
    )
    
    print("System initialization completed!")
    
    # Example: Generate Daily Routine Tracker
    print("\nStarting to generate Daily Routine Tracker application...")
    
    description = """A personalization software application that helps users track and optimize 
their daily routines and habits. Users can input their routines and the software provides 
personalized recommendations for improvements to help users optimize their daily schedules. 
The software also offers features like progress tracking and reminders to help users stay 
consistent with their routines."""
    
    requirements = [
        "Users should be able to add, edit, and delete daily habits",
        "The system should provide personalized improvement recommendations",
        "The system should track user progress and consistency",
        "The system should send reminders to help users maintain habits",
        "The system should provide visual progress reports"
    ]
    
    project_name = "DailyRoutineTracker"
    
    try:
        result = await coordinator.generate_application(
            description=description,
            requirements=requirements,
            project_name=project_name
        )
        
        print("\n[OK] Code and tests generated successfully!")
        print(f"Project Name: {result['project_name']}")
        print(f"Code Files: {len(result['code']['files'])}")
        print(f"Test Files: {len(result['tests']['test_files'])}")
        
        # Display usage statistics
        print("\n[STATS] LLM Usage Statistics:")
        stats = usage_tracker.get_total_stats()
        print(f"Total API Calls: {stats['total_api_calls']}")
        print(f"Total Tokens: {stats['total_tokens']}")
        print(f"Prompt Tokens: {stats['total_prompt_tokens']}")
        print(f"Completion Tokens: {stats['total_completion_tokens']}")
        
        # Export report
        usage_tracker.export_report("usage_report.json")
        print("\nUsage report exported to usage_report.json")
        
    except Exception as e:
        print(f"\n[ERROR] Generation failed: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        planner_agent.cleanup()
        code_agent.cleanup()
        test_agent.cleanup()
        verifier_agent.cleanup()
        coordinator.cleanup()
        print("\nSystem cleanup completed")


if __name__ == "__main__":
    asyncio.run(main())

