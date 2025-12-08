"""
Prompt Storage Utility
Author: Jinghang Sun
Student ID: 12583592

Utility functions for storing and retrieving user prompts using MCP Database Server.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import os


class PromptStorage:
    """
    Utility class for storing and retrieving prompts using MCP Database Server
    """
    
    def __init__(self, mcp_access):
        """
        Initialize Prompt Storage
        
        Args:
            mcp_access: AgentMCPAccess instance for database operations
        """
        self.mcp_access = mcp_access
        # Note: _ensure_table_exists() should be called explicitly before use
        # It's async and cannot be called in __init__
    
    async def _ensure_table_exists(self):
        """Ensure the prompts table exists in the database"""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS prompts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            description TEXT NOT NULL,
            requirements TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'active',
            notes TEXT
        )
        """
        
        try:
            result = await self.mcp_access.query_database(create_table_sql, [])
            print("[Prompt Storage] Prompts table created/verified")
        except Exception as e:
            print(f"[Prompt Storage] Error creating table: {e}")
            # Table might already exist, continue
    
    async def save_prompt(
        self,
        project_name: str,
        description: str,
        requirements: List[str],
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Save a prompt to the database
        
        Args:
            project_name: Name of the project
            description: Software description
            requirements: List of requirements
            notes: Optional notes
            
        Returns:
            Dictionary with save result
        """
        requirements_json = json.dumps(requirements, ensure_ascii=False)
        timestamp = datetime.now().isoformat()
        
        insert_sql = """
        INSERT INTO prompts (project_name, description, requirements, created_at, updated_at, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        try:
            # Convert params to strings for database query (SQLite accepts strings)
            params = [
                project_name,
                description,
                requirements_json,
                timestamp,
                timestamp,
                'active',
                notes or ''
            ]
            result = await self.mcp_access.query_database(insert_sql, params)
            
            if result and result.get('success'):
                return {
                    "success": True,
                    "message": "Prompt saved successfully"
                }
            else:
                return {
                    "success": False,
                    "error": result.get('error', 'Unknown error') if result else 'No result returned'
                }
        except Exception as e:
            print(f"[Prompt Storage] Error saving prompt: {e}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_prompt(self, prompt_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a prompt by ID
        
        Args:
            prompt_id: Prompt ID
            
        Returns:
            Prompt data or None
        """
        select_sql = "SELECT * FROM prompts WHERE id = ?"
        
        try:
            result = await self.mcp_access.query_database(select_sql, [str(prompt_id)])
            
            if result and result.get('success') and result.get('result'):
                rows = result['result']
                if isinstance(rows, list) and len(rows) > 0:
                    row = rows[0]
                    return {
                        "id": row.get('id'),
                        "project_name": row.get('project_name'),
                        "description": row.get('description'),
                        "requirements": json.loads(row.get('requirements', '[]')),
                        "created_at": row.get('created_at'),
                        "updated_at": row.get('updated_at'),
                        "status": row.get('status'),
                        "notes": row.get('notes')
                    }
            
            if result.get('success') and result.get('result'):
                rows = result['result']
                if rows and len(rows) > 0:
                    row = rows[0]
                    return {
                        "id": row.get('id'),
                        "project_name": row.get('project_name'),
                        "description": row.get('description'),
                        "requirements": json.loads(row.get('requirements', '[]')),
                        "created_at": row.get('created_at'),
                        "updated_at": row.get('updated_at'),
                        "status": row.get('status'),
                        "notes": row.get('notes')
                    }
        except Exception as e:
            print(f"[Prompt Storage] Error getting prompt: {e}")
        
        return None
    
    async def get_all_prompts(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all prompts
        
        Args:
            limit: Maximum number of prompts to return
            
        Returns:
            List of prompts
        """
        select_sql = "SELECT * FROM prompts WHERE status = 'active' ORDER BY created_at DESC LIMIT ?"
        
        try:
            result = await self.mcp_access.query_database(select_sql, [str(limit)])
            
            if result and result.get('success') and result.get('result'):
                rows = result['result']
                if isinstance(rows, list):
                    prompts = []
                    for row in rows:
                        prompts.append({
                            "id": row.get('id'),
                            "project_name": row.get('project_name'),
                            "description": row.get('description'),
                            "requirements": json.loads(row.get('requirements', '[]')),
                            "created_at": row.get('created_at'),
                            "updated_at": row.get('updated_at'),
                            "status": row.get('status'),
                            "notes": row.get('notes')
                        })
                    return prompts
        except Exception as e:
            print(f"[Prompt Storage] Error getting prompts: {e}")
        
        return []
    
    async def get_prompt_by_project_name(self, project_name: str) -> Optional[Dict[str, Any]]:
        """
        Get the latest prompt for a project name
        
        Args:
            project_name: Project name
            
        Returns:
            Prompt data or None
        """
        select_sql = "SELECT * FROM prompts WHERE project_name = ? AND status = 'active' ORDER BY created_at DESC LIMIT 1"
        
        try:
            result = await self.mcp_access.query_database(select_sql, [str(project_name)])
            
            if result and result.get('success') and result.get('result'):
                rows = result['result']
                if isinstance(rows, list) and len(rows) > 0:
                    row = rows[0]
                    return {
                        "id": row.get('id'),
                        "project_name": row.get('project_name'),
                        "description": row.get('description'),
                        "requirements": json.loads(row.get('requirements', '[]')),
                        "created_at": row.get('created_at'),
                        "updated_at": row.get('updated_at'),
                        "status": row.get('status'),
                        "notes": row.get('notes')
                    }
        except Exception as e:
            print(f"[Prompt Storage] Error getting prompt by project name: {e}")
        
        return None
    
    async def initialize_default_prompt(self):
        """
        Initialize the default Daily Routine Tracker prompt
        """
        default_description = """A personalization software application that helps users track and optimize their daily routines and habits. Users can input their routines and the software provides personalized recommendations for improvements to help users optimize their daily schedules. The software also offers features like progress tracking and reminders to help users stay consistent with their routines."""
        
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
        
        # Check if default prompt already exists
        existing = await self.get_prompt_by_project_name("Daily Routine Tracker")
        if existing:
            print("[Prompt Storage] Default prompt already exists")
            return existing
        
        # Save default prompt
        result = await self.save_prompt(
            project_name="Daily Routine Tracker",
            description=default_description,
            requirements=default_requirements,
            notes="Default prompt for Daily Routine Tracker application"
        )
        
        if result.get('success'):
            print("[Prompt Storage] Default prompt initialized successfully")
            return await self.get_prompt_by_project_name("Daily Routine Tracker")
        else:
            print(f"[Prompt Storage] Failed to initialize default prompt: {result.get('error')}")
            return None

