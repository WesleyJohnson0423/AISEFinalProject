"""
Web UI for AI Coder
Author: [Your Name]
Student ID: [Your Student ID]

Streamlit-based web interface for the AI Coder application.
"""

import streamlit as st
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server import MCPServer
from mcp.client import MCPClient
from agents.code_agent import CodeAgent
from agents.test_agent import TestAgent
from agents.coordinator import CoordinatorAgent
from agents.planner_agent import PlannerAgent
from agents.verifier_agent import VerifierAgent
from utils.llm_client import LLMClient
from tracking.usage_tracker import UsageTracker
import json


# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = False
    st.session_state.usage_tracker = None
    st.session_state.coordinator = None
    st.session_state.mcp_server = None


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
        
        # Create MCP server
        print("[DEBUG] Creating MCP server...")
        mcp_server = MCPServer()
        st.session_state.mcp_server = mcp_server
        print("[DEBUG] [OK] MCP server created")
        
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
        
        # Create MCP clients
        print("[DEBUG] Creating MCP clients...")
        planner_mcp = MCPClient("planner_agent", mcp_server)
        code_mcp = MCPClient("code_agent", mcp_server)
        test_mcp = MCPClient("test_agent", mcp_server)
        verifier_mcp = MCPClient("verifier_agent", mcp_server)
        coordinator_mcp = MCPClient("coordinator", mcp_server)
        print("[DEBUG] [OK] MCP clients created")
        
        # Create agents
        print("[DEBUG] Creating agents...")
        planner_agent = PlannerAgent(
            agent_id="planner_agent",
            mcp_client=planner_mcp,
            llm_client=planner_llm,
            usage_tracker=usage_tracker
        )
        print("[DEBUG] [OK] Planner agent created")
        
        code_agent = CodeAgent(
            agent_id="code_agent",
            mcp_client=code_mcp,
            llm_client=code_llm,
            usage_tracker=usage_tracker
        )
        print("[DEBUG] [OK] Code agent created")
        
        test_agent = TestAgent(
            agent_id="test_agent",
            mcp_client=test_mcp,
            llm_client=test_llm,
            usage_tracker=usage_tracker
        )
        print("[DEBUG] [OK] Test agent created")
        
        verifier_agent = VerifierAgent(
            agent_id="verifier_agent",
            mcp_client=verifier_mcp,
            llm_client=verifier_llm,
            usage_tracker=usage_tracker
        )
        print("[DEBUG] [OK] Verifier agent created")
        
        coordinator = CoordinatorAgent(
            agent_id="coordinator",
            mcp_client=coordinator_mcp,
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
    tab1, tab2, tab3 = st.tabs(["📝 Code Generation", "📋 Example Project", "📈 Usage Report"])
    
    with tab1:
        st.header("Generate Code and Test Cases")
        
        # Input form
        with st.form("generation_form"):
            project_name = st.text_input(
                "Project Name",
                value="Daily Routine Tracker",
                help="Enter the name of the project to generate"
            )
            
            description = st.text_area(
                "Software Description",
                height=150,
                value="A personalization software application that helps users track and optimize their daily routines and habits. Users can input their routines and the software provides personalized recommendations for improvements to help users optimize their daily schedules. The software also offers features like progress tracking and reminders to help users stay consistent with their routines.",
                help="Provide a detailed description of the software application to generate"
            )
            
            st.subheader("Requirements List")
            st.info("💡 Default requirements include all FR1-FR6 and NFR1-NFR5. You can modify or add more requirements below.")
            num_requirements = st.number_input("Number of Requirements", min_value=1, max_value=30, value=26)
            
            requirements = []
            default_requirements = [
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
                    value=default_requirements[i] if i < len(default_requirements) else ""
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


if __name__ == "__main__":
    main()

