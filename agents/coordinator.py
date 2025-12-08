"""
Coordinator Agent
Author: Jinghang Sun
Student ID: 12583592

This agent coordinates the workflow between code generation and test generation agents.
Uses BaseAgentV3 for consistency (MCP access available if needed).
"""

from typing import Dict, Any, Optional
from .base_agent_v3 import BaseAgentV3
from utils.prompt_storage import PromptStorage


class CoordinatorAgent(BaseAgentV3):
    """
    Agent that coordinates the multi-agent workflow
    Uses BaseAgentV3 for consistency (MCP access available for future use)
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.planner_agent_id = "planner_agent"
        self.code_agent_id = "code_agent"
        self.test_agent_id = "test_agent"
        self.verifier_agent_id = "verifier_agent"
        # Initialize prompt storage
        self.prompt_storage = PromptStorage(self.mcp_access)
    
    async def handle_generate_application(self, params: Dict[str, Any], sender: str) -> Dict[str, Any]:
        """
        Handle application generation request (coordinates code and test generation)
        
        Args:
            params: Contains 'description' and 'requirements'
            sender: ID of the requesting agent (usually UI)
            
        Returns:
            Dictionary with generated code and tests
        """
        description = params.get("description", "")
        requirements = params.get("requirements", [])
        project_name = params.get("project_name", "project")
        
        return await self.generate_application(description, requirements, project_name)
    
    async def generate_application(
        self,
        description: str,
        requirements: list,
        project_name: str
    ) -> Dict[str, Any]:
        """
        Generate complete application (plan -> code -> tests -> verify) by coordinating agents
        Follows the Multi-Agent Workflow: Orchestrator -> Planner -> Developer -> Tester -> Verifier
        
        Args:
            description: Software description
            requirements: List of requirements
            project_name: Name of the project
            
        Returns:
            Dictionary containing generated code and tests
        """
        # Save user prompt to database using MCP
        try:
            await self.prompt_storage._ensure_table_exists()
            save_result = await self.prompt_storage.save_prompt(
                project_name=project_name,
                description=description,
                requirements=requirements,
                notes=f"Generated via multi-agent system"
            )
            if save_result.get('success'):
                print(f"[Coordinator] Prompt saved successfully for project: {project_name}")
            else:
                print(f"[Coordinator] Warning: Failed to save prompt: {save_result.get('error')}")
        except Exception as e:
            print(f"[Coordinator] Warning: Error saving prompt: {e}")
            # Continue even if saving fails
        
        # Step 1: Planning Phase - Planner Agent analyzes requirements
        await self.send_notification("task_started", {
            "task": "planning",
            "project_name": project_name
        })
        
        plan_result = await self.send_request(
            receiver=self.planner_agent_id,
            method="create_plan",
            params={
                "description": description,
                "requirements": requirements
            }
        )
        
        if plan_result.get("status") != "success":
            raise Exception(f"Planning failed: {plan_result}")
        
        await self.send_notification("task_completed", {
            "task": "planning",
            "project_name": project_name,
            "result": plan_result
        })
        
        # Step 2: Code Generation Phase - Developer Agent generates code based on plan
        await self.send_notification("task_started", {
            "task": "code_generation",
            "project_name": project_name
        })
        
        code_result = await self.send_request(
            receiver=self.code_agent_id,
            method="generate_code",
            params={
                "description": description,
                "requirements": requirements,
                "project_name": project_name,
                "plan": plan_result.get("plan", {})  # Pass plan to code agent
            }
        )
        
        if code_result.get("status") != "success":
            raise Exception(f"Code generation failed: {code_result}")
        
        await self.send_notification("task_completed", {
            "task": "code_generation",
            "project_name": project_name,
            "result": code_result
        })
        
        # Step 3: Verification Phase - Verifier Agent checks code quality
        await self.send_notification("task_started", {
            "task": "verification",
            "project_name": project_name
        })
        
        verify_result = await self.send_request(
            receiver=self.verifier_agent_id,
            method="verify_code",
            params={
                "code_files": code_result.get("files", {}),
                "project_name": project_name
            }
        )
        
        if verify_result.get("status") != "success":
            # Log warnings but don't fail - code might still be usable
            print(f"[WARNING] Verification found issues: {verify_result.get('issues', [])}")
        
        await self.send_notification("task_completed", {
            "task": "verification",
            "project_name": project_name,
            "result": verify_result
        })
        
        # Step 4: Test Generation Phase - Tester Agent generates tests
        await self.send_notification("task_started", {
            "task": "test_generation",
            "project_name": project_name
        })
        
        test_result = await self.send_request(
            receiver=self.test_agent_id,
            method="generate_tests",
            params={
                "code_files": code_result.get("files", {}),
                "project_name": project_name
            }
        )
        
        if test_result.get("status") != "success":
            raise Exception(f"Test generation failed: {test_result}")
        
        await self.send_notification("task_completed", {
            "task": "test_generation",
            "project_name": project_name,
            "result": test_result
        })
        
        # Return combined result
        return {
            "status": "success",
            "project_name": project_name,
            "plan": plan_result,
            "code": code_result,
            "verification": verify_result,
            "tests": test_result
        }
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute coordination task
        
        Args:
            task: Task containing description and requirements
            
        Returns:
            Complete application generation result
        """
        return await self.generate_application(
            description=task.get("description", ""),
            requirements=task.get("requirements", []),
            project_name=task.get("project_name", "project")
        )

