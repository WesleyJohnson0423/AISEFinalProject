"""
Test Generation Agent
Author: Jinghang Sun
Student ID: 12583592

This agent is responsible for generating test cases for the generated code.
Uses MCP (Model Context Protocol) for external file operations.
"""

from typing import Dict, Any
from .base_agent_v3 import BaseAgentV3
import os


class TestAgent(BaseAgentV3):
    """
    Agent specialized in generating test cases
    Uses MCP for file operations (read/write through filesystem MCP server)
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.output_dir = "generated_tests"
        # Directory will be created when writing files via MCP
    
    async def handle_generate_tests(self, params: Dict[str, Any], sender: str) -> Dict[str, Any]:
        """
        Handle test generation request
        
        Args:
            params: Contains 'code_files' and 'project_name'
            sender: ID of the requesting agent
            
        Returns:
            Dictionary with generated test files
        """
        code_files = params.get("code_files", {})
        project_name = params.get("project_name", "project")
        
        return await self.generate_tests(code_files, project_name)
    
    async def generate_tests(
        self,
        code_files: Dict[str, str],
        project_name: str
    ) -> Dict[str, Any]:
        """
        Generate test cases for the given code files
        
        Args:
            code_files: Dictionary mapping file paths to file contents
            project_name: Name of the project
            
        Returns:
            Dictionary containing generated test files
        """
        # Read code files using MCP filesystem server
        code_content = ""
        for filepath, content_path in code_files.items():
            try:
                # Try to read file via MCP
                result = await self.read_file(content_path)
                file_content = result.get('content', '')
                if file_content:
                    code_content += f"\n\n# File: {filepath}\n{file_content}\n"
            except Exception as e:
                # Fallback: try direct file read
                try:
                    if os.path.exists(content_path):
                        with open(content_path, 'r', encoding='utf-8') as f:
                            code_content += f"\n\n# File: {filepath}\n{f.read()}\n"
                except Exception as fallback_error:
                    print(f"[WARNING] Could not read file {content_path}: {e}, fallback also failed: {fallback_error}")
        
        # Create system prompt for test generation
        system_prompt = """You are an expert software tester. Your task is to generate 
comprehensive test cases for the provided code.

Guidelines:
1. Generate unit tests for all major functions and classes
2. Include edge cases and error handling tests
3. Use pytest framework for Python code
4. Ensure good test coverage (aim for >80%)
5. Include both positive and negative test cases
6. Add clear test descriptions and assertions
7. Follow testing best practices
8. Test all CRUD operations (Create, Read, Update, Delete)
9. Test data type conversions (especially time objects)
10. Test UI functionality if applicable
11. Test recommendation generation
12. Test progress tracking functionality
13. Test reminder functionality
14. Test data persistence

Return the test code in a structured format that can be parsed into separate test files."""
        
        # Create user prompt
        user_prompt = f"""Generate comprehensive test cases for the following code:

{code_content}

Project Name: {project_name}

Please generate:
1. Unit test files corresponding to each source file
2. Integration tests if applicable
3. Test configuration files (pytest.ini, conftest.py if needed)

Format your response as a JSON object with test file paths as keys and test code as values.
Example:
{{
  "test_main.py": "test code here",
  "test_utils.py": "test code here",
  "pytest.ini": "pytest configuration here"
}}"""
        
        # Generate tests using LLM
        response = await self.llm_client.generate(
            prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=4000,
            temperature=0.7
        )
        
        # Parse response and save files
        generated_tests = await self._parse_and_save_tests(response, project_name)
        
        return {
            "status": "success",
            "project_name": project_name,
            "test_files": generated_tests,
            "output_dir": os.path.join(self.output_dir, project_name)
        }
    
    async def _parse_and_save_tests(self, response: str, project_name: str) -> Dict[str, str]:
        """
        Parse LLM response and save test files
        
        Args:
            response: LLM response containing test code
            project_name: Name of the project
            
        Returns:
            Dictionary mapping test file paths to file contents
        """
        import json
        import re
        
        # Try to extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            try:
                test_dict = json.loads(json_match.group())
            except json.JSONDecodeError:
                # If JSON parsing fails, create a simple structure
                test_dict = {
                    "test_main.py": response
                }
        else:
            # If no JSON found, create a simple structure
            test_dict = {
                "test_main.py": response
            }
        
        # Save files using MCP filesystem server
        test_dir = os.path.join(self.output_dir, project_name)
        
        saved_files = {}
        for filepath, content in test_dict.items():
            full_path = os.path.join(test_dir, filepath)
            # Normalize path
            full_path = os.path.normpath(full_path)
            # Convert to forward slashes for MCP (cross-platform)
            full_path = full_path.replace('\\', '/')
            
            # Create directory if needed (via MCP)
            dir_path = os.path.dirname(full_path)
            if dir_path and dir_path != test_dir:
                try:
                    await self.create_directory(dir_path)
                except Exception as e:
                    print(f"[WARNING] Could not create directory {dir_path}: {e}")
                    # Continue anyway, MCP write_file may create parent directories
            
            # Write file content using MCP
            try:
                result = await self.write_file(full_path, content)
                if result.get('status') == 'success' or 'content' in result:
                    saved_files[filepath] = full_path
                else:
                    print(f"[WARNING] Failed to write file {full_path}: {result}")
            except Exception as e:
                print(f"[ERROR] Failed to write file {full_path} via MCP: {e}")
                # Fallback: try direct file write as last resort
                try:
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)
                    with open(full_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    saved_files[filepath] = full_path
                    print(f"[INFO] Used fallback direct file write for {full_path}")
                except Exception as fallback_error:
                    print(f"[ERROR] Fallback also failed for {full_path}: {fallback_error}")
        
        return saved_files
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute test generation task
        
        Args:
            task: Task containing code files and project name
            
        Returns:
            Generated test result
        """
        return await self.generate_tests(
            code_files=task.get("code_files", {}),
            project_name=task.get("project_name", "project")
        )

