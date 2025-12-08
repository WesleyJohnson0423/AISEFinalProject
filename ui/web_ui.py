"""
Web UI for AI Coder
Author: Jinghang Sun
Student ID: 12583592

Streamlit-based web interface for the AI Coder application.
"""

import streamlit as st
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
from utils.prompt_storage import PromptStorage
import json


# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = False
    st.session_state.usage_tracker = None
    st.session_state.coordinator = None
    st.session_state.message_server = None
    st.session_state.mcp_manager = None
    st.session_state.prompt_storage = None


def initialize_system():
    """Initialize the multi-agent system"""
    if st.session_state.initialized:
        return
    
    import traceback
    import sys
    
    try:
        print("=" * 50)
        print("Initializing multi-agent system...")
        print(f"Python executable: {sys.executable}")
        print(f"Python path: {sys.path[:3]}")  # Print first 3 paths
        
        # Test OpenAI import first
        print("\n[DEBUG] Testing OpenAI import...")
        try:
            from openai import OpenAI
            print("[DEBUG] [OK] OpenAI import successful")
            print(f"[DEBUG] OpenAI location: {OpenAI.__module__}")
        except ImportError as e:
            print(f"[DEBUG] [ERROR] OpenAI import failed: {e}")
            print(f"[DEBUG] Full traceback:")
            traceback.print_exc()
            raise
        
        # Create usage tracker
        print("[DEBUG] Creating usage tracker...")
        usage_tracker = UsageTracker()
        st.session_state.usage_tracker = usage_tracker
        print("[DEBUG] [OK] Usage tracker created")
        
        # Create message server for agent-to-agent communication
        print("[DEBUG] Creating message server...")
        message_server = AgentMessageServer()
        st.session_state.message_server = message_server
        print("[DEBUG] [OK] Message server created")
        
        # Initialize MCP Manager for external tool access
        print("[DEBUG] Initializing MCP Manager...")
        mcp_manager = MultiAgentMCPManager()
        st.session_state.mcp_manager = mcp_manager
        
        # Initialize all MCP servers (lifecycle management)
        print("[DEBUG] Initializing MCP server connections...")
        async def init_mcp_servers():
            await mcp_manager.initialize_all_servers()
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(init_mcp_servers())
        loop.close()
        
        mcp_access = mcp_manager.get_mcp_access()
        print("[DEBUG] [OK] MCP Manager initialized")
        
        # Initialize Prompt Storage and default prompt
        print("[DEBUG] Initializing Prompt Storage...")
        prompt_storage = PromptStorage(mcp_access)
        st.session_state.prompt_storage = prompt_storage
        
        # Initialize default prompt asynchronously
        async def init_default_prompt():
            await prompt_storage._ensure_table_exists()
            await prompt_storage.initialize_default_prompt()
        
        # Run initialization
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(init_default_prompt())
        loop.close()
        print("[DEBUG] [OK] Prompt Storage initialized with default prompt")
        
        # Create LLM clients for each agent
        print("[DEBUG] Creating LLM clients...")
        planner_llm = LLMClient(usage_tracker=usage_tracker, agent_id="planner_agent")
        print("[DEBUG] [OK] Planner agent LLM client created")
        code_llm = LLMClient(usage_tracker=usage_tracker, agent_id="code_agent")
        print("[DEBUG] [OK] Code agent LLM client created")
        test_llm = LLMClient(usage_tracker=usage_tracker, agent_id="test_agent")
        print("[DEBUG] [OK] Test agent LLM client created")
        verifier_llm = LLMClient(usage_tracker=usage_tracker, agent_id="verifier_agent")
        print("[DEBUG] [OK] Verifier agent LLM client created")
        coordinator_llm = LLMClient(usage_tracker=usage_tracker, agent_id="coordinator")
        print("[DEBUG] [OK] Coordinator LLM client created")
        
        # Create message clients for agent-to-agent communication
        print("[DEBUG] Creating message clients...")
        planner_msg = AgentMessageClient("planner_agent", message_server)
        code_msg = AgentMessageClient("code_agent", message_server)
        test_msg = AgentMessageClient("test_agent", message_server)
        verifier_msg = AgentMessageClient("verifier_agent", message_server)
        coordinator_msg = AgentMessageClient("coordinator", message_server)
        print("[DEBUG] [OK] Message clients created")
        
        # Create agents (using BaseAgentV3 with MCP access)
        print("[DEBUG] Creating agents...")
        planner_agent = PlannerAgent(
            agent_id="planner_agent",
            message_client=planner_msg,
            mcp_access=mcp_access,
            llm_client=planner_llm,
            usage_tracker=usage_tracker
        )
        print("[DEBUG] [OK] Planner agent created")
        
        code_agent = CodeAgent(
            agent_id="code_agent",
            message_client=code_msg,
            mcp_access=mcp_access,
            llm_client=code_llm,
            usage_tracker=usage_tracker
        )
        print("[DEBUG] [OK] Code agent created")
        
        test_agent = TestAgent(
            agent_id="test_agent",
            message_client=test_msg,
            mcp_access=mcp_access,
            llm_client=test_llm,
            usage_tracker=usage_tracker
        )
        print("[DEBUG] [OK] Test agent created")
        
        verifier_agent = VerifierAgent(
            agent_id="verifier_agent",
            message_client=verifier_msg,
            mcp_access=mcp_access,
            llm_client=verifier_llm,
            usage_tracker=usage_tracker
        )
        print("[DEBUG] [OK] Verifier agent created")
        
        coordinator = CoordinatorAgent(
            agent_id="coordinator",
            message_client=coordinator_msg,
            mcp_access=mcp_access,
            llm_client=coordinator_llm,
            usage_tracker=usage_tracker
        )
        print("[DEBUG] [OK] Coordinator agent created")
        
        st.session_state.coordinator = coordinator
        st.session_state.initialized = True
        
        print("[DEBUG] [OK] System initialization completed successfully!")
        print("=" * 50)
        return True
    except Exception as e:
        print("\n" + "=" * 50)
        print("[ERROR] INITIALIZATION FAILED")
        print(f"Error: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        print("\nFull traceback:")
        traceback.print_exc()
        print("=" * 50)
        st.error(f"Initialization failed: {str(e)}")
        st.exception(e)
        return False


async def generate_application(description: str, requirements: list, project_name: str):
    """Generate application using the coordinator agent"""
    coordinator = st.session_state.coordinator
    
    result = await coordinator.generate_application(
        description=description,
        requirements=requirements,
        project_name=project_name
    )
    
    return result


def main():
    """Main UI function"""
    st.set_page_config(
        page_title="AI Coder - Multi-Agent System",
        page_icon="🤖",
        layout="wide"
    )
    
    st.title("🤖 AI Coder - Multi-Agent System with MCP")
    st.markdown("### Code generation tool based on multi-agent system and MCP protocol")
    
    # Initialize system
    if not st.session_state.initialized:
        with st.spinner("Initializing multi-agent system..."):
            if not initialize_system():
                st.stop()
        st.success("System initialized successfully!")
    
    # Sidebar for usage statistics
    with st.sidebar:
        st.header("📊 LLM Usage Statistics")
        
        if st.session_state.usage_tracker:
            stats = st.session_state.usage_tracker.get_total_stats()
            
            st.metric("Total API Calls", stats["total_api_calls"])
            st.metric("Total Tokens", stats["total_tokens"])
            st.metric("Prompt Tokens", stats["total_prompt_tokens"])
            st.metric("Completion Tokens", stats["total_completion_tokens"])
            
            if stats["total_cost"]:
                st.metric("Total Cost", f"${stats['total_cost']:.4f}")
            
            # Agent statistics
            st.subheader("Agent Statistics")
            for agent_id, agent_stats in stats["agent_stats"].items():
                with st.expander(agent_id):
                    st.write(f"API Calls: {agent_stats['api_calls']}")
                    st.write(f"Total Tokens: {agent_stats['total_tokens']}")
            
            # Reset button
            if st.button("Reset Statistics"):
                st.session_state.usage_tracker.reset()
                st.rerun()
    
    # Main content area
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Code Generation", "📋 Example Project", "📈 Usage Report", "📚 Prompt History"])
    
    with tab1:
        st.header("Generate Code and Test Cases")
        
        # Check if a prompt was loaded from history
        if 'loaded_prompt' in st.session_state and st.session_state.loaded_prompt:
            loaded = st.session_state.loaded_prompt
            default_project_name = loaded.get('project_name', 'Daily Routine Tracker')
            default_description = loaded.get('description', '')
            default_requirements = loaded.get('requirements', [])
            st.success(f"✅ Loaded prompt: {default_project_name}")
            if st.button("Clear Loaded Prompt"):
                del st.session_state.loaded_prompt
                st.rerun()
        else:
            default_project_name = "Daily Routine Tracker"
            default_description = "A personalization software application that helps users track and optimize their daily routines and habits. Users can input their routines and the software provides personalized recommendations for improvements to help users optimize their daily schedules. The software also offers features like progress tracking and reminders to help users stay consistent with their routines."
            default_requirements = []
        
        # Input form
        with st.form("generation_form"):
            project_name = st.text_input(
                "Project Name",
                value=default_project_name,
                help="Enter the name of the project to generate"
            )
            
            description = st.text_area(
                "Software Description",
                height=150,
                value=default_description,
                help="Provide a detailed description of the software application to generate"
            )
            
            st.subheader("Requirements List")
            st.info("💡 Default requirements include all FR1-FR6 and NFR1-NFR5. You can modify or add more requirements below.")
            
            # Use loaded requirements if available, otherwise use defaults
            if 'loaded_prompt' in st.session_state and st.session_state.loaded_prompt:
                loaded_reqs = st.session_state.loaded_prompt.get('requirements', [])
                num_requirements = st.number_input("Number of Requirements", min_value=1, max_value=30, value=len(loaded_reqs) if loaded_reqs else 26)
            else:
                num_requirements = st.number_input("Number of Requirements", min_value=1, max_value=30, value=26)
            
            requirements = []
            # Get default requirements list
            if 'loaded_prompt' in st.session_state and st.session_state.loaded_prompt:
                loaded_reqs = st.session_state.loaded_prompt.get('requirements', [])
                default_requirements_list = loaded_reqs if loaded_reqs else []
            else:
                default_requirements_list = [
                    "FR1.1: Users can create new routines (name, time, frequency, category)",
                    "FR1.2: Users can EDIT existing routines (CRITICAL - must be fully functional with proper UI)",
                    "FR1.3: Users can delete routines",
                    "FR1.4: Users can view all routines list",
                    "FR2.1: System generates optimization suggestions based on routine time distribution",
                    "FR2.2: System identifies conflicts or overlapping tasks",
                    "FR2.3: Suggestions MUST include reasoning (e.g., 'Tasks too concentrated in evening causes stress')",
                    "FR2.4: UI must display daily recommendations clearly and prominently",
                    "FR3.1: Users can mark routines as 'completed / not completed' for each day",
                    "FR3.2: System records completion history for each routine",
                    "FR3.3: System displays recent completion rates (7-day chart, 30-day statistics)",
                    "FR4.1: Users can set reminder times for routines",
                    "FR4.2: System sends reminders at specified times",
                    "FR4.3: System records reminder trigger timestamps",
                    "FR5.1: System saves routines, completion records, recommendation records",
                    "FR5.2: Data persists after system restart (file or database)",
                    "FR5.3: System must handle data read/write without corruption",
                    "FR6.1: UI must allow users to input software description and functional requirements",
                    "FR6.2: UI must provide 'Generate Code' button",
                    "FR6.3: UI must display generated executable code",
                    "FR6.4: UI must display corresponding test code",
                    "FR6.5: UI must display LLM API call count and token usage",
                    "NFR1: Generated code must be executable and implement at least part of FR1-FR5",
                    "NFR2: Generated file structure must be clear (e.g., /src, /tests, /ui, /data)",
                    "NFR3: System must use MCP as communication medium between multi-agents",
                    "NFR4: Response time for generated code should be < 10 seconds (can be relaxed based on LLM performance)",
                    "NFR5: Must record token usage, total tokens, and total API call count for each API call"
                ]
            
            for i in range(int(num_requirements)):
                req = st.text_input(
                    f"Requirement {i+1}",
                    key=f"req_{i}",
                    value=default_requirements_list[i] if i < len(default_requirements_list) else ""
                )
                if req:
                    requirements.append(req)
            
            submitted = st.form_submit_button("🚀 Generate Code and Tests", use_container_width=True)
        
        # Generate button clicked
        if submitted:
            if not description or not requirements:
                st.warning("Please fill in the software description and at least one requirement")
            else:
                with st.spinner("Generating code and test cases, please wait..."):
                    try:
                        # Run async function
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        result = loop.run_until_complete(
                            generate_application(description, requirements, project_name)
                        )
                        loop.close()
                        
                        st.success("✅ Code and test cases generated successfully!")
                        
                        # Display results
                        st.subheader("📁 Generated Code Files")
                        code_files = result.get("code", {}).get("files", {})
                        for filepath, full_path in code_files.items():
                            with st.expander(f"📄 {filepath}"):
                                with open(full_path, 'r', encoding='utf-8') as f:
                                    st.code(f.read(), language='python' if filepath.endswith('.py') else 'text')
                        
                        st.subheader("🧪 Generated Test Files")
                        test_files = result.get("tests", {}).get("test_files", {})
                        for filepath, full_path in test_files.items():
                            with st.expander(f"📄 {filepath}"):
                                with open(full_path, 'r', encoding='utf-8') as f:
                                    st.code(f.read(), language='python')
                        
                        # Download buttons
                        st.download_button(
                            "📥 Download Code (JSON)",
                            data=json.dumps(result, indent=2, ensure_ascii=False),
                            file_name=f"{project_name}_code.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Generation failed: {str(e)}")
                        st.exception(e)
    
    with tab2:
        st.header("Example Project: Daily Routine Tracker")
        st.markdown("""
        This is a personalized software application that helps users track and optimize their daily routines and habits.
        
        **Main Features:**
        - Users can input, edit, and delete daily habits
        - The system provides personalized improvement recommendations
        - Progress tracking and consistency analysis
        - Reminder functionality to help users maintain habits
        - Visual progress reports
        
        **How to Use:**
        1. In the "Code Generation" tab, use the default project name and description
        2. Modify the requirements list as needed
        3. Click the "Generate Code and Tests" button
        4. View the generated code and test cases
        """)
    
    with tab3:
        st.header("LLM Usage Report")
        
        if st.session_state.usage_tracker:
            stats = st.session_state.usage_tracker.get_total_stats()
            
            # Export report
            if st.button("Export Usage Report"):
                report_path = "usage_report.json"
                st.session_state.usage_tracker.export_report(report_path)
                
                with open(report_path, 'r', encoding='utf-8') as f:
                    st.download_button(
                        "📥 Download Report",
                        data=f.read(),
                        file_name="usage_report.json",
                        mime="application/json"
                    )
            
            # Display detailed statistics
            st.json(stats)
    
    with tab4:
        st.header("📚 Prompt History")
        st.markdown("View and manage saved prompts. You can load a saved prompt to use for code generation.")
        
        if st.session_state.prompt_storage:
            # Load prompts
            async def load_prompts():
                return await st.session_state.prompt_storage.get_all_prompts(limit=50)
            
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                prompts = loop.run_until_complete(load_prompts())
                loop.close()
                
                if prompts:
                    st.info(f"Found {len(prompts)} saved prompt(s)")
                    
                    # Display prompts
                    for prompt in prompts:
                        with st.expander(f"📄 {prompt.get('project_name', 'Unknown')} - {prompt.get('created_at', 'Unknown date')}"):
                            st.markdown(f"**Project Name:** {prompt.get('project_name', 'N/A')}")
                            st.markdown(f"**Created:** {prompt.get('created_at', 'N/A')}")
                            
                            st.markdown("**Description:**")
                            st.text_area(
                                "Description",
                                value=prompt.get('description', ''),
                                height=100,
                                key=f"desc_{prompt.get('id')}",
                                disabled=True
                            )
                            
                            st.markdown("**Requirements:**")
                            requirements = prompt.get('requirements', [])
                            for i, req in enumerate(requirements):
                                st.text(f"{i+1}. {req}")
                            
                            if prompt.get('notes'):
                                st.markdown(f"**Notes:** {prompt.get('notes')}")
                            
                            # Load button
                            if st.button(f"📥 Load This Prompt", key=f"load_{prompt.get('id')}"):
                                st.session_state.loaded_prompt = prompt
                                st.success(f"Prompt loaded! Switch to 'Code Generation' tab to use it.")
                                st.rerun()
                else:
                    st.info("No saved prompts yet. Prompts will be saved automatically when you generate code.")
                    
                    # Show default prompt if available
                    async def load_default():
                        return await st.session_state.prompt_storage.get_prompt_by_project_name("Daily Routine Tracker")
                    
                    try:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        default_prompt = loop.run_until_complete(load_default())
                        loop.close()
                        
                        if default_prompt:
                            st.subheader("📋 Default Prompt: Daily Routine Tracker")
                            st.markdown("**Description:**")
                            st.text_area(
                                "Description",
                                value=default_prompt.get('description', ''),
                                height=100,
                                key="default_desc",
                                disabled=True
                            )
                            
                            st.markdown("**Requirements:**")
                            requirements = default_prompt.get('requirements', [])
                            for i, req in enumerate(requirements):
                                st.text(f"{i+1}. {req}")
                            
                            if st.button("📥 Use Default Prompt", key="load_default"):
                                st.session_state.loaded_prompt = default_prompt
                                st.success("Default prompt loaded! Switch to 'Code Generation' tab to use it.")
                                st.rerun()
                    except Exception as e:
                        st.warning(f"Could not load default prompt: {e}")
                        
            except Exception as e:
                st.error(f"Error loading prompts: {e}")
                st.exception(e)
        else:
            st.warning("Prompt storage not initialized. Please restart the application.")


if __name__ == "__main__":
    main()

