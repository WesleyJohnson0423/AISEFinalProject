"""
Planner Agent
Author: Jinghang Sun
Student ID: 12583592

This agent analyzes requirements and creates a development plan.
Uses BaseAgentV3 for consistency (MCP access available if needed).
"""

from typing import Dict, Any
from .base_agent_v3 import BaseAgentV3


class PlannerAgent(BaseAgentV3):
    """
    Agent specialized in requirement analysis and planning
    Uses BaseAgentV3 for consistency (MCP access available for future use)
    """
    
    async def handle_create_plan(self, params: Dict[str, Any], sender: str) -> Dict[str, Any]:
        """
        Handle planning request
        
        Args:
            params: Contains 'description' and 'requirements'
            sender: ID of the requesting agent
            
        Returns:
            Dictionary with development plan
        """
        description = params.get("description", "")
        requirements = params.get("requirements", [])
        
        return await self.create_plan(description, requirements)
    
    async def create_plan(
        self,
        description: str,
        requirements: list
    ) -> Dict[str, Any]:
        """
        Create a detailed development plan based on requirements
        
        Args:
            description: Software description
            requirements: List of requirements
            
        Returns:
            Dictionary containing development plan
        """
        # Create system prompt for planning
        system_prompt = """You are an expert software architect and project planner. 
Your task is to analyze software requirements and create a detailed, actionable development plan.

Guidelines:
1. Break down requirements into clear modules and components
2. Define file structure (e.g., /src, /tests, /ui, /data)
3. List all functions and classes needed
4. Identify dependencies between modules
5. Create a step-by-step implementation plan
6. Ensure the plan covers all functional requirements (FR1-FR6)
7. Consider non-functional requirements (NFR1-NFR5)

Output a structured plan that can guide code generation."""
        
        # Create user prompt with detailed requirements
        requirements_text = "\n".join([f"- {req}" for req in requirements])
        
        user_prompt = f"""Analyze the following software requirements and create a detailed development plan:

Description:
{description}

Requirements:
{requirements_text}

Please create a development plan that includes:

1. **Module Structure**:
   - List all modules/components needed
   - Define clear separation of concerns (Data Layer, UI Layer, Logic Layer)

2. **File Structure**:
   - Organize files into directories (e.g., src/, tests/, ui/, data/)
   - List all files that need to be created

3. **Function/Class List**:
   - List all functions and classes with their purposes
   - Define interfaces and dependencies

4. **Implementation Steps**:
   - Step-by-step plan for implementation
   - Order of development (dependencies first)

5. **Key Features to Implement**:
   - FR1: Routine management (CRUD operations - Create, Read, Update, Delete)
   - FR2: Personalized recommendations with reasoning (UI must display prominently)
   - FR3: Progress tracking with history (completion rates, charts, statistics)
   - FR4: Reminder system (set reminders, trigger notifications, record timestamps)
   - FR5: Data persistence (file or database, must persist after restart)
   - FR6: User interface (input forms, display code, show usage statistics)
   
6. **Non-Functional Requirements**:
   - NFR1: Code must be executable
   - NFR2: Clear file structure (src/, tests/, ui/, data/)
   - NFR3: Use MCP for multi-agent communication
   - NFR4: Performance considerations
   - NFR5: LLM usage tracking

Format your response as a JSON object with the following structure:
{{
  "modules": ["module1", "module2", ...],
  "file_structure": {{
    "src/": ["file1.py", "file2.py", ...],
    "tests/": ["test_file1.py", ...],
    "ui/": ["ui_file.html", ...],
    "data/": ["database.py", ...]
  }},
  "functions": [
    {{"name": "function_name", "module": "module_name", "purpose": "..."}},
    ...
  ],
  "classes": [
    {{"name": "ClassName", "module": "module_name", "purpose": "..."}},
    ...
  ],
  "implementation_steps": [
    "Step 1: ...",
    "Step 2: ...",
    ...
  ],
  "dependencies": ["package1", "package2", ...]
}}"""
        
        # Generate plan using LLM
        response = await self.llm_client.generate(
            prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=3000,
            temperature=0.7
        )
        
        # Parse response
        plan = self._parse_plan(response)
        
        return {
            "status": "success",
            "plan": plan,
            "raw_response": response
        }
    
    def _parse_plan(self, response: str) -> Dict[str, Any]:
        """
        Parse LLM response into structured plan
        
        Args:
            response: LLM response containing plan
            
        Returns:
            Dictionary with parsed plan
        """
        import json
        import re
        
        # Try to extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        
        # If JSON parsing fails, create a basic structure
        return {
            "modules": ["data", "logic", "ui"],
            "file_structure": {
                "src/": ["main.py", "models.py", "utils.py"],
                "tests/": ["test_main.py"]
            },
            "functions": [],
            "classes": [],
            "implementation_steps": ["Parse the raw response for implementation"],
            "dependencies": [],
            "raw_response": response
        }
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute planning task
        
        Args:
            task: Task containing description and requirements
            
        Returns:
            Development plan
        """
        return await self.create_plan(
            description=task.get("description", ""),
            requirements=task.get("requirements", [])
        )

