"""
Code Generation Agent
Author: Jinghang Sun
Student ID: 12583592

This agent is responsible for generating executable code based on
software descriptions and requirements.
"""

from typing import Dict, Any
from .base_agent import BaseAgent
import os


class CodeAgent(BaseAgent):
    """
    Agent specialized in generating executable code
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.output_dir = "generated_code"
        os.makedirs(self.output_dir, exist_ok=True)
    
    async def handle_generate_code(self, params: Dict[str, Any], sender: str) -> Dict[str, Any]:
        """
        Handle code generation request
        
        Args:
            params: Contains 'description' and 'requirements'
            sender: ID of the requesting agent
            
        Returns:
            Dictionary with generated code and file paths
        """
        description = params.get("description", "")
        requirements = params.get("requirements", [])
        project_name = params.get("project_name", "project")
        plan = params.get("plan", {})
        
        return await self.generate_code(description, requirements, project_name, plan)
    
    async def generate_code(
        self,
        description: str,
        requirements: list,
        project_name: str,
        plan: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate executable code based on description, requirements, and optional plan
        
        Args:
            description: Software description
            requirements: List of requirements
            project_name: Name of the project
            plan: Optional development plan from Planner Agent
            
        Returns:
            Dictionary containing generated code files
        """
        # Create system prompt for code generation
        system_prompt = """You are an expert software developer. Your task is to generate 
complete, executable, and well-structured code based on software descriptions, requirements, and development plans.

CRITICAL REQUIREMENTS:
1. Generate production-ready code with proper error handling
2. Include necessary imports and dependencies
3. Add comments explaining key functions and logic
4. Follow best practices and coding standards
5. Make the code modular and maintainable with clear file structure (src/, tests/, ui/, data/)
6. Include a README.md file with setup instructions
7. Include a requirements.txt file with all dependencies
8. Ensure ALL functional requirements are implemented:
   - FR1: Routine management (Create, Read, Update, Delete) - MUST be fully functional
   - FR2: Personalized recommendations with reasoning
   - FR3: Progress tracking with completion history
   - FR4: Reminder functionality
   - FR5: Data persistence (file or database)
   - FR6: User interface (if applicable)
9. Code must be executable and runnable
10. Handle data type conversions properly (e.g., string to time objects for SQLAlchemy)
11. Include proper UI for editing existing items
12. Include UI for displaying daily recommendations
13. Use modern, professional UI templates (Bootstrap, Tailwind CSS, or similar CSS frameworks)
14. Make the UI visually appealing with proper styling, colors, and layout
15. Implement OpenAI API integration for generating intelligent recommendations

CRITICAL IMPLEMENTATION REQUIREMENTS (Based on Common Issues):

A. SQLAlchemy Time Type Handling (MUST IMPLEMENT CORRECTLY):
   - SQLite Time columns ONLY accept Python time objects, NOT datetime objects
   - When receiving time input from forms (e.g., "08:00" string), convert to time object:
     * Use: from datetime import time; time_obj = time(hour, minute)
     * OR: time_dt = datetime.strptime(time_str, '%H:%M'); time_obj = time_dt.time()
   - NEVER pass datetime objects directly to Time columns
   - Apply this conversion in ALL routes that handle time data (add, edit, update)

B. Flask Version Compatibility (MUST IMPLEMENT):
   - DO NOT use @app.before_first_request (deprecated in Flask 2.2+)
   - Instead, use: with app.app_context(): db.create_all()
   - Initialize database tables before first request using app context

C. Path and Import Handling (MUST IMPLEMENT):
   - If using relative imports (from src.models import ...), add path handling:
     * import sys, os
     * sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
   - Use absolute paths for template folders and database files
   - Calculate base_dir and use os.path.join() for cross-platform compatibility

D. Error Handling (MUST IMPLEMENT):
   - Add try-except blocks for time parsing with fallback values
   - Handle ValueError when parsing time strings
   - Provide meaningful error messages

E. Template Path Configuration (MUST IMPLEMENT):
   - If templates are in ui/templates/, configure Flask with:
     * app = Flask(__name__, template_folder=template_dir)
   - Use absolute paths calculated from __file__ location

F. Database Path Configuration (MUST IMPLEMENT):
   - Use absolute paths for SQLite database files
   - Ensure data/ directory exists before creating database
   - Use os.path.join() for path construction

G. UI Design and Styling (MUST IMPLEMENT):
   - Use modern CSS framework (Bootstrap 5, Tailwind CSS, or Material Design)
   - Include responsive design for mobile and desktop
   - Use professional color scheme and typography
   - Add proper spacing, shadows, and visual hierarchy
   - Make forms and buttons visually appealing
   - Include icons where appropriate (Font Awesome, Material Icons, etc.)
   - Ensure recommendations section is prominently displayed with good styling

H. OpenAI API Integration for Recommendations (MUST IMPLEMENT):
   - Integrate OpenAI API to generate intelligent, personalized recommendations
   - Create a function that calls OpenAI API with routine data
   - Pass routine information (name, time, frequency, category, completion history) to OpenAI
   - Use OpenAI to analyze patterns and generate recommendations with reasoning
   - Store API key in environment variable (OPENAI_API_KEY)
   - Automatically generate recommendations after:
     * Adding a new routine
     * Editing an existing routine
     * Deleting a routine
   - Cache recommendations or regenerate on demand
   - Handle API errors gracefully with fallback messages
   - Include OpenAI API call in requirements.txt (openai package)

Return the code in a structured format that can be parsed into separate files."""
        
        # Create user prompt with detailed requirements
        requirements_text = "\n".join([f"- {req}" for req in requirements])
        
        # Include plan information if available
        plan_info = ""
        if plan:
            plan_info = f"""
Development Plan (from Planner Agent):
{plan.get('raw_response', 'Plan available but not parsed')}
"""
        
        # Include detailed functional requirements
        detailed_requirements = """
FUNCTIONAL REQUIREMENTS (MUST IMPLEMENT):

FR1: Routine Management
- FR1.1: Users can create new routines (name, time, frequency, category)
- FR1.2: Users can EDIT existing routines (CRITICAL - must be fully functional with proper UI)
- FR1.3: Users can delete routines
- FR1.4: Users can view all routines list

FR2: Personalized Recommendations
- FR2.1: System generates optimization suggestions based on routine time distribution
- FR2.2: System identifies conflicts or overlapping tasks
- FR2.3: Suggestions MUST include reasoning (e.g., "Tasks too concentrated in evening causes stress")
- FR2.4: UI must display daily recommendations clearly and prominently (CRITICAL - must be visible and functional)

FR3: Progress Tracking
- FR3.1: Users can mark routines as "completed / not completed" for each day
- FR3.2: System records completion history for each routine
- FR3.3: System displays recent completion rates (7-day chart, 30-day statistics)

FR4: Reminders
- FR4.1: Users can set reminder times for routines
- FR4.2: System sends reminders at specified times (local notification or simple text prompt)
- FR4.3: System records reminder trigger timestamps

FR5: Data Storage
- FR5.1: System saves routines, completion records, recommendation records
- FR5.2: Data persists after system restart (file storage or simple database)
- FR5.3: System must handle data read/write without corruption

FR6: User Interface
- FR6.1: UI must allow users to input software description and functional requirements
- FR6.2: UI must provide "Generate Code" button
- FR6.3: UI must display generated executable code
- FR6.4: UI must display corresponding test code
- FR6.5: UI must display LLM API call count and token usage

NON-FUNCTIONAL REQUIREMENTS (MUST IMPLEMENT):

NFR1: Executability
- Generated code must be executable and implement at least part of FR1-FR5 basic functionality

NFR2: Maintainability
- Generated file structure must be clear (e.g., /src, /tests, /ui, /data)

NFR3: Multi-Agent Collaboration
- System must use MCP (Model Context Protocol) as communication medium between multi-agents

NFR4: Performance
- Response time for generated code should be < 10 seconds (can be relaxed based on LLM performance)

NFR5: LLM Usage Tracking
- Must record token usage, total tokens, and total API call count for each API call
"""
        
        user_prompt = f"""Generate complete executable code for the following software:
{plan_info}

Description:
{description}

User Requirements:
{requirements_text}

{detailed_requirements}

Project Name: {project_name}

CRITICAL IMPLEMENTATION NOTES:

1. EDIT functionality (FR1.2) MUST be fully working - users must be able to edit existing routines
2. Recommendations UI (FR2.4) MUST be visible and functional - show daily suggestions
3. Handle time data types correctly - convert string inputs to proper time objects

TIME TYPE CONVERSION (CRITICAL - Common Error):
   - When receiving time from form: request.form['time'] returns string like "08:00"
   - SQLite Time column requires Python time object, NOT datetime object
   - CORRECT implementation:
     from datetime import time as time_class
     hour, minute = map(int, time_str.split(':'))
     time_obj = time_class(hour, minute)
   - OR: time_dt = datetime.strptime(time_str, '%H:%M'); time_obj = time_dt.time()
   - Apply this in BOTH add_routine() and edit_routine() functions
   - Add try-except for error handling

FLASK COMPATIBILITY (CRITICAL):
   - DO NOT use @app.before_first_request (deprecated)
   - Use: with app.app_context(): db.create_all() at startup
   - Initialize database before running app
   - MUST set app.secret_key for flash messages and sessions:
     app.secret_key = os.urandom(24).hex()  # Or use a fixed string for development

PATH HANDLING (CRITICAL):
   - Add sys.path.insert() if using relative imports
   - Use absolute paths for templates and database
   - Calculate paths from __file__ location

UI DESIGN (CRITICAL):
   - Use Bootstrap 5 or Tailwind CSS for modern, professional styling
   - Include CDN links in HTML templates: 
     * Bootstrap: <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
     * Icons: <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css">
   - Use Bootstrap classes: container, card, btn, form-control, etc.
   - Make recommendations section visually prominent with cards or alerts
   - Add proper spacing, colors, and visual hierarchy
   - Ensure responsive design works on mobile devices

OPENAI API INTEGRATION FOR RECOMMENDATIONS (CRITICAL):
   - Create a function: get_openai_recommendations(routines) that:
     * Imports: from openai import OpenAI (NOT import openai)
     * MUST use OpenAI API v1.0.0+ syntax (NOT the old openai.Completion.create)
     * MUST directly use the AI Coder system's .env file from project root (../../.env)
     * The generated code MUST load the .env file from the parent project root directory
     * Implementation approach (MANDATORY):
       - Import: from openai import OpenAI; from dotenv import load_dotenv; import os
       - Calculate project root: current_file = os.path.abspath(__file__)
       - Go up 3 levels: project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_file)))
       - Load parent .env: parent_env = os.path.join(project_root, '.env'); load_dotenv(parent_env)
       - Also try: load_dotenv() for current directory fallback
       - Get API key: api_key = os.getenv('OPENAI_API_KEY')
       - Create client: client = OpenAI(api_key=api_key)  # NEW API v1.0.0+
       - Call API: response = client.chat.completions.create(
           model="gpt-4o",  # or "gpt-3.5-turbo"
           messages=[
             {{"role": "system", "content": "You are a helpful assistant..."}},
             {{"role": "user", "content": prompt}}
           ],
           temperature=0.5,
           max_tokens=300
         )
       - Extract: recommendations_text = response.choices[0].message.content
       - DO NOT use: openai.Completion.create (OLD API, deprecated)
       - DO NOT use: openai.api_key = api_key (OLD API, deprecated)
       - DO NOT require users to set up their own .env file - use the parent system's .env directly
       - If API key not found, return error message but still try to use environment variable as fallback
     * Constructs a prompt with all routine information
     * Calls OpenAI API (gpt-4o or gpt-3.5-turbo) to analyze routines using NEW API syntax
     * Returns formatted recommendations with reasoning
   - Automatically call this function AFTER:
     * add_routine() completes successfully
     * edit_routine() completes successfully
     * delete_routine() completes successfully
   - Display recommendations on the main page (index route)
   - Handle API errors gracefully (try-except, show fallback message)
   - Include openai and python-dotenv packages in requirements.txt
   - Example prompt structure:
     "Analyze the following daily routines and provide personalized optimization recommendations:
     [List all routines with time, frequency, category]
     Consider: time distribution, conflicts, balance, health patterns.
     Provide 3-5 recommendations with clear reasoning for each."
   - Store recommendations in database or session for persistence

4. Ensure all CRUD operations work properly
5. Include proper form handling for editing
6. Display recommendations prominently in the UI with good styling
7. Use absolute paths for all file operations (templates, database, etc.)
8. Add proper error handling for all data conversions
9. Automatically trigger OpenAI recommendation generation after add/edit/delete operations

Please generate:
1. Main application code files (with full CRUD functionality)
   - Include OpenAI API integration for recommendations
   - Auto-trigger recommendations after add/edit/delete operations
2. UI files (HTML templates with Bootstrap 5 or Tailwind CSS styling)
   - Modern, professional design with responsive layout
   - Prominently displayed recommendations section with beautiful cards
   - Beautiful forms and buttons with proper styling
   - Icons (Bootstrap Icons or Font Awesome)
3. Data models with proper relationships
4. Utility functions for OpenAI API recommendations
   - Function to call OpenAI API with routine data
   - Function to format and display recommendations
   - Error handling for API calls
5. Configuration files
   - .env.example with OPENAI_API_KEY variable (optional - will use parent system's .env if available)
   - Note: Generated app will automatically use the AI Coder system's .env file if it exists in parent directory
6. README.md with setup instructions
   - Include OpenAI API key setup instructions
7. requirements.txt with all dependencies (specify compatible versions - CRITICAL):
   - Must include: openai>=1.3.0, python-dotenv>=1.0.0
   - Flask version compatibility (CRITICAL - prevents common errors):
     * Flask>=2.0.1,<3.0
     * Werkzeug>=2.3,<3.0  # Compatible with Flask 2.0.1 (prevents url_quote import error)
     * Flask-SQLAlchemy>=2.5.1,<3.0
     * SQLAlchemy<2.0,>=1.4.0  # Flask-SQLAlchemy 2.5.1 requires SQLAlchemy < 2.0 (prevents __all__ attribute error)
   - Example requirements.txt content:
     Flask>=2.0.1,<3.0
     Werkzeug>=2.3,<3.0
     Flask-SQLAlchemy>=2.5.1,<3.0
     SQLAlchemy<2.0,>=1.4.0
     openai>=1.3.0
     python-dotenv>=1.0.0
   - These version constraints prevent common compatibility errors we've encountered

CRITICAL CODE TEMPLATES - USE THESE EXACT PATTERNS:

1. main.py structure (MUST follow this exact pattern):
   - Import: sys, os, Flask, SQLAlchemy, datetime.time
   - Add path: sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
   - Import models: from src.models import Routine, init_db, db
   - Calculate paths: base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
   - Create Flask app: app = Flask(__name__, template_folder=template_dir)
   - Database URI: app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{{os.path.join(data_dir, "routine.db")}}'
   - CRITICAL: Set secret_key: app.secret_key = os.urandom(24).hex()  # Required for flash() and sessions
   - Initialize db: db.init_app(app)
   - Startup: with app.app_context(): init_db(db)

2. models.py structure (MUST follow this exact pattern):
   - Create: db = SQLAlchemy() (NOT db = SQLAlchemy(app))
   - Define Routine model with: id, name, time (db.Time type), frequency, category, completion_history
   - Function: def init_db(db_instance): db_instance.create_all()

3. Time conversion (MUST use this exact pattern):
   - time_str = request.form['time']
   - hour, minute = map(int, time_str.split(':'))
   - routine_time = time(hour, minute)  # Use time() NOT datetime.strptime()

4. Template flash messages (MUST use this exact pattern):
   - Use: {{% with messages = get_flashed_messages() %}}
   - Loop: {{% for message in messages %}}
   - Display: {{{{ message }}}}
   - DO NOT use: {{ flash() }}

5. Bootstrap template (MUST include):
   - CSS: <link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css'>
   - Icons: <link href='https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css'>
   - JS: <script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>

Format your response as a JSON object with file paths as keys and file contents as values.
Example:
{{
  "src/main.py": "code content here",
  "src/models.py": "data models here",
  "src/utils.py": "utility functions here",
  "ui/templates/index.html": "UI template here",
  "ui/templates/edit.html": "Edit form template here",
  "data/database.py": "database setup here",
  "README.md": "documentation here",
  "requirements.txt": "Flask>=2.0.1,<3.0\\nWerkzeug>=2.3,<3.0\\nFlask-SQLAlchemy>=2.5.1,<3.0\\nSQLAlchemy<2.0,>=1.4.0\\nopenai>=1.3.0\\npython-dotenv>=1.0.0"
}}

CRITICAL CHECKLIST - Before generating code, ensure ALL of these are included:
✓ Flask secret_key is set (app.secret_key = os.urandom(24).hex())
✓ OpenAI API uses v1.0.0+ syntax (from openai import OpenAI, client.chat.completions.create)
✓ Time conversion uses time() not datetime (time(hour, minute))
✓ Flask app_context() used instead of @app.before_first_request
✓ sys.path.insert() for relative imports
✓ Absolute paths for templates and database
✓ Jinja2 flash messages use get_flashed_messages() not flash()
✓ Bootstrap 5 CDN links included
✓ requirements.txt has correct version constraints (Flask, Werkzeug, SQLAlchemy compatibility)
✓ Database initialization uses single db instance

IMPORTANT: Follow the code templates EXACTLY. Do not deviate from the patterns shown above."""
        
        # Generate code using LLM
        # Using lower temperature for more consistent, accurate code generation
        # Note: max_tokens depends on model capabilities
        # - gpt-4o: supports up to 16384 tokens
        # - gpt-4-turbo-preview: supports up to 4096 tokens
        # We use 8000 for gpt-4o to allow for longer code generation
        response = await self.llm_client.generate(
            prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=8000,  # gpt-4o supports up to 16384, using 8000 for safety
            temperature=0.3  # Lower temperature for more deterministic output
        )
        
        # Parse response and save files
        generated_files = self._parse_and_save_code(response, project_name)
        
        return {
            "status": "success",
            "project_name": project_name,
            "files": generated_files,
            "output_dir": os.path.join(self.output_dir, project_name)
        }
    
    def _parse_and_save_code(self, response: str, project_name: str) -> Dict[str, str]:
        """
        Parse LLM response and save code files
        
        Args:
            response: LLM response containing code
            project_name: Name of the project
            
        Returns:
            Dictionary mapping file paths to file contents
        """
        import json
        import re
        
        # Try to extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            try:
                code_dict = json.loads(json_match.group())
            except json.JSONDecodeError:
                # If JSON parsing fails, create a simple structure
                code_dict = {
                    "main.py": response,
                    "README.md": f"# {project_name}\n\nGenerated code for the project."
                }
        else:
            # If no JSON found, create a simple structure
            code_dict = {
                "main.py": response,
                "README.md": f"# {project_name}\n\nGenerated code for the project."
            }
        
        # Save files
        project_dir = os.path.join(self.output_dir, project_name)
        os.makedirs(project_dir, exist_ok=True)
        
        saved_files = {}
        for filepath, content in code_dict.items():
            full_path = os.path.join(project_dir, filepath)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            saved_files[filepath] = full_path
        
        return saved_files
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute code generation task
        
        Args:
            task: Task containing description and requirements
            
        Returns:
            Generated code result
        """
        return await self.generate_code(
            description=task.get("description", ""),
            requirements=task.get("requirements", []),
            project_name=task.get("project_name", "project")
        )

