"""
Verifier Agent
Author: Jinghang Sun
Student ID: 12583592

This agent verifies that generated code is executable and complete.
Uses MCP (Model Context Protocol) for external file operations.
"""

from typing import Dict, Any
from .base_agent_v3 import BaseAgentV3
import os
import ast
import re


class VerifierAgent(BaseAgentV3):
    """
    Agent specialized in verifying code quality and executability
    Uses MCP for file operations (read through filesystem MCP server)
    """
    
    async def handle_verify_code(self, params: Dict[str, Any], sender: str) -> Dict[str, Any]:
        """
        Handle code verification request
        
        Args:
            params: Contains 'code_files' and 'project_name'
            sender: ID of the requesting agent
            
        Returns:
            Dictionary with verification results
        """
        code_files = params.get("code_files", {})
        project_name = params.get("project_name", "project")
        
        return await self.verify_code(code_files, project_name)
    
    async def verify_code(
        self,
        code_files: Dict[str, str],
        project_name: str
    ) -> Dict[str, Any]:
        """
        Verify that generated code is executable and complete
        
        Args:
            code_files: Dictionary mapping file paths to file contents
            project_name: Name of the project
            
        Returns:
            Dictionary containing verification results
        """
        issues = []
        warnings = []
        verified_files = []
        
        # Check each code file using MCP filesystem server
        for filepath, full_path in code_files.items():
            # Try to read file via MCP to check if it exists
            try:
                result = await self.read_file(full_path)
                content = result.get('content', '')
                if not content:
                    issues.append(f"File is empty or could not be read: {filepath}")
                    continue
            except Exception as e:
                # Fallback: try direct file read
                try:
                    if not os.path.exists(full_path):
                        issues.append(f"File not found: {filepath}")
                        continue
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except Exception as fallback_error:
                    issues.append(f"Error reading {filepath}: {str(e)}, fallback also failed: {str(fallback_error)}")
                    continue
            
            # Read and check the file
            try:
                
                # Check if it's a Python file
                if filepath.endswith('.py'):
                    # Try to parse as Python AST
                    try:
                        ast.parse(content)
                        verified_files.append(filepath)
                    except SyntaxError as e:
                        issues.append(f"Syntax error in {filepath}: {str(e)}")
                    
                    # Check for common issues
                    if 'TODO' in content or 'FIXME' in content:
                        warnings.append(f"{filepath} contains TODO/FIXME comments")
                    
                    # Check for imports
                    if not re.search(r'^import\s+\w+|^from\s+\w+\s+import', content, re.MULTILINE):
                        if 'main.py' in filepath or 'app.py' in filepath:
                            warnings.append(f"{filepath} might be missing imports")
                
                else:
                    # Non-Python file, just check if it exists and is readable
                    verified_files.append(filepath)
            
            except Exception as e:
                issues.append(f"Error reading {filepath}: {str(e)}")
        
        # Check for essential files
        essential_files = ['main.py', 'requirements.txt', 'README.md']
        missing_files = []
        for essential in essential_files:
            found = any(essential in fp for fp in code_files.keys())
            if not found:
                missing_files.append(essential)
        
        if missing_files:
            warnings.append(f"Missing essential files: {', '.join(missing_files)}")
        
        # Create verification report
        is_valid = len(issues) == 0
        
        return {
            "status": "success" if is_valid else "issues_found",
            "is_valid": is_valid,
            "verified_files": verified_files,
            "issues": issues,
            "warnings": warnings,
            "summary": {
                "total_files": len(code_files),
                "verified": len(verified_files),
                "issues_count": len(issues),
                "warnings_count": len(warnings)
            }
        }
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute verification task
        
        Args:
            task: Task containing code files and project name
            
        Returns:
            Verification result
        """
        return await self.verify_code(
            code_files=task.get("code_files", {}),
            project_name=task.get("project_name", "project")
        )

