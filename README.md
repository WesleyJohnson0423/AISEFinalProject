# Multi-Agent System with Model Context Protocol (MCP)

## Overview

This project implements a multi-agent AI system that generates complete software applications through collaborative agent workflows. The system uses **Model Context Protocol (MCP)** for agents to access external tools and resources, while maintaining a separate **Agent Messaging System** for inter-agent communication.

## Architecture

### Two-Layer Communication Architecture

The system employs a dual-communication architecture:

1. **Agent Messaging System** - For agent-to-agent communication
   - Direct message passing between agents
   - Request/response and notification patterns
   - Independent of MCP

2. **Model Context Protocol (MCP)** - For external tool access
   - Agents access external systems (filesystem, database, APIs) through MCP
   - Official MCP standard implementation with JSON-RPC 2.0
   - Host manages multiple independent MCP servers

```
┌─────────────────────────────────────────────────────────┐
│                    Multi-Agent System                    │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ Coordinator  │  │   Planner    │  │    Code      │ │
│  │   Agent      │  │    Agent     │  │    Agent     │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘ │
│         │                  │                  │         │
│         └──────────────────┼──────────────────┘         │
│                            │                            │
│                    Agent Messaging                      │
│                    (Agent ↔ Agent)                       │
│                            │                            │
│  ┌──────────────┐  ┌──────────────┐                   │
│  │    Test      │  │   Verifier   │                   │
│  │   Agent      │  │    Agent     │                   │
│  └──────┬───────┘  └──────┬───────┘                   │
│         │                  │                            │
└─────────┼──────────────────┼────────────────────────────┘
          │                  │
          │                  │
          ▼                  ▼
┌─────────────────────────────────────────────────────────┐
│                    MCP Host                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ Filesystem   │  │  Database    │  │   GitHub     │ │
│  │ MCP Server   │  │ MCP Server   │  │ MCP Server   │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│                                                          │
│  ┌──────────────┐                                       │
│  │   Sentry     │                                       │
│  │ MCP Server   │                                       │
│  └──────────────┘                                       │
└─────────────────────────────────────────────────────────┘
```

## Agent Roles and Responsibilities

### 1. Coordinator Agent

**Role**: Orchestrates the entire workflow and coordinates all other agents.

**Responsibilities**:
- Receives user requests (description, requirements, project name)
- Manages the sequential workflow: Planning → Code Generation → Verification → Test Generation
- Saves user prompts to database using MCP Database Server
- Sends notifications for task progress tracking
- Aggregates results from all agents

**Tools Access**:
- **MCP Tools**: Database operations (via `PromptStorage` for saving prompts)
- **Agent Messaging**: Sends requests to Planner, Code, Test, and Verifier agents

**Key Methods**:
- `generate_application()`: Main orchestration method
- `handle_generate_application()`: Handles incoming requests

### 2. Planner Agent

**Role**: Analyzes requirements and creates detailed development plans.

**Responsibilities**:
- Analyzes software descriptions and functional requirements
- Creates structured development plans with:
  - Module structure
  - File organization (src/, tests/, ui/, data/)
  - Function/class definitions
  - Implementation steps
  - Dependencies

**Tools Access**:
- **LLM**: Uses OpenAI API to generate planning documents
- **Agent Messaging**: Receives planning requests from Coordinator

**Key Methods**:
- `create_plan()`: Generates development plan using LLM
- `handle_create_plan()`: Handles planning requests

### 3. Code Agent

**Role**: Generates executable application code based on plans and requirements.

**Responsibilities**:
- Generates complete, production-ready code
- Creates proper file structure (main.py at root, src/ for modules)
- Implements all functional requirements
- Includes error handling, comments, and documentation
- Generates README.md and requirements.txt

**Tools Access**:
- **MCP Tools**:
  - `filesystem/read_file`: Read existing files
  - `filesystem/write_file`: Write generated code files
  - `filesystem/create_directory`: Create project directories
- **LLM**: Uses OpenAI API for code generation
- **Agent Messaging**: Receives code generation requests from Coordinator

**Key Methods**:
- `generate_code()`: Main code generation method
- `_parse_and_save_code()`: Parses LLM response and saves files via MCP

### 4. Test Agent

**Role**: Generates comprehensive test cases for the generated code.

**Responsibilities**:
- Reads generated code files
- Generates unit tests, integration tests, and test fixtures
- Creates test files with proper structure (conftest.py, test_*.py)
- Ensures test coverage for major functions and classes

**Tools Access**:
- **MCP Tools**:
  - `filesystem/read_file`: Read generated code files
  - `filesystem/write_file`: Write test files
  - `filesystem/create_directory`: Create test directories
- **LLM**: Uses OpenAI API for test generation
- **Agent Messaging**: Receives test generation requests from Coordinator

**Key Methods**:
- `generate_tests()`: Main test generation method
- `_parse_and_save_tests()`: Parses LLM response and saves test files via MCP

### 5. Verifier Agent

**Role**: Verifies code quality, executability, and completeness.

**Responsibilities**:
- Validates generated code syntax (AST parsing)
- Checks for common issues (TODOs, missing imports, syntax errors)
- Verifies file structure and organization
- Reports warnings and errors

**Tools Access**:
- **MCP Tools**:
  - `filesystem/read_file`: Read code files for verification
- **Agent Messaging**: Receives verification requests from Coordinator

**Key Methods**:
- `verify_code()`: Main verification method
- Checks Python syntax, file structure, and code quality

## Collaboration Pattern

### Workflow Sequence

```
User Request
    │
    ▼
Coordinator Agent
    │
    ├─► Step 1: Planning
    │       │
    │       └─► Planner Agent
    │               │
    │               └─► Returns: Development Plan
    │
    ├─► Step 2: Code Generation
    │       │
    │       └─► Code Agent
    │               │
    │               ├─► Uses MCP: Read/Write Files
    │               └─► Returns: Generated Code Files
    │
    ├─► Step 3: Verification
    │       │
    │       └─► Verifier Agent
    │               │
    │               ├─► Uses MCP: Read Files
    │               └─► Returns: Verification Results
    │
    └─► Step 4: Test Generation
            │
            └─► Test Agent
                    │
                    ├─► Uses MCP: Read Code, Write Tests
                    └─► Returns: Generated Test Files
    │
    ▼
Final Result (Code + Tests + Verification)
```

### Communication Patterns

1. **Request-Response Pattern**:
   - Coordinator sends requests to specialized agents
   - Agents respond with results
   - Example: `coordinator.send_request("code_agent", "generate_code", params)`

2. **Notification Pattern**:
   - Coordinator broadcasts task progress
   - All agents can listen to notifications
   - Example: `coordinator.send_notification("task_started", {"task": "code_generation"})`

3. **MCP Tool Calls**:
   - Agents call external tools through MCP Host
   - Example: `await agent.write_file(path, content)` → MCP → Filesystem Server

## MCP Framework Components

### 1. MCP Host (`mcp/host.py`)

**Purpose**: Manages connections to multiple independent MCP servers.

**Key Features**:
- One-to-one relationship: one client per server
- Lifecycle management: initialize, operate, shutdown
- Capability negotiation during initialization
- Tool/resource aggregation from all servers

**Key Methods**:
- `connect_server()`: Connect to an MCP server and create dedicated client
- `disconnect_server()`: Disconnect and cleanup server connection
- `get_client()`: Get client for a specific server
- `get_all_tools()`: Aggregate tools from all servers
- `initialize_server()`: Initialize server connection (lifecycle)

### 2. MCP Server (`mcp/server_v2.py`)

**Purpose**: Implements MCP server following official JSON-RPC 2.0 standard.

**Key Features**:
- Tool registration and execution
- Resource management
- Prompt management
- Lifecycle support (initialize, shutdown, exit)
- Capability negotiation

**Key Methods**:
- `register_tool()`: Register a callable tool
- `register_resource()`: Register a data resource
- `_handle_initialize()`: Handle client initialization
- `_handle_shutdown()`: Handle shutdown request

### 3. MCP Client (`mcp/client_v2.py`)

**Purpose**: Client that maintains connection to a single MCP server.

**Key Features**:
- Tool invocation
- Resource access
- Lifecycle management
- Capability negotiation

**Key Methods**:
- `call_tool()`: Call a tool on the server
- `list_tools()`: List available tools
- `initialize()`: Initialize connection with capability negotiation
- `shutdown()`: Gracefully shutdown connection

### 4. Agent MCP Access Layer (`mcp/agent_mcp_access.py`)

**Purpose**: Unified interface for agents to access external MCP tools.

**Key Features**:
- Simplified API for agents
- Server abstraction
- Convenience methods for common operations

**Key Methods**:
- `call_external_tool()`: Call tool on external server
- `read_file()`: Read file via filesystem server
- `write_file()`: Write file via filesystem server
- `query_database()`: Execute database query
- `get_sentry_issues()`: Get Sentry issues
- `get_github_file()`: Get file from GitHub

### 5. External MCP Servers (`mcp/external_servers/`)

#### Filesystem MCP Server (`filesystem_server.py`)

**Tools**:
- `filesystem/read_file`: Read file content
- `filesystem/write_file`: Write file content
- `filesystem/list_directory`: List directory contents
- `filesystem/create_directory`: Create directory

**Usage**: Code Agent, Test Agent, Verifier Agent use this for file operations.

#### Database MCP Server (`database_server.py`)

**Tools**:
- `database/execute_query`: Execute SQL query
- `database/get_schema`: Get database schema

**Usage**: Coordinator Agent uses this via `PromptStorage` to save user prompts.

#### Sentry MCP Server (`sentry_server.py`)

**Tools**:
- `sentry/get_issues`: Get Sentry issues
- `sentry/get_issue_details`: Get issue details

**Usage**: Available for future error tracking integration.

#### GitHub MCP Server (`github_server.py`)

**Tools**:
- `github/get_file`: Get file from GitHub repository
- `github/search_code`: Search code in repository
- `github/list_files`: List repository files

**Usage**: Available for future GitHub integration.

### 6. Multi-Agent MCP Manager (`mcp/multi_agent_mcp_manager.py`)

**Purpose**: Initializes and manages all external MCP servers for the multi-agent system.

**Key Features**:
- Initializes MCP Host
- Connects all external servers (Filesystem, Database, Sentry, GitHub)
- Provides `AgentMCPAccess` instance for agents
- Manages server lifecycle

**Key Methods**:
- `get_mcp_access()`: Get access layer for agents
- `initialize_all_servers()`: Initialize all server connections
- `list_external_servers()`: List connected servers

## Agent Messaging System

### Components

1. **Agent Message Server** (`agent_messaging/server.py`):
   - Routes messages between agents
   - Manages agent registration
   - Handles request/response and notifications

2. **Agent Message Client** (`agent_messaging/client.py`):
   - Agents use this to send/receive messages
   - Provides `send_request()` and `send_notification()` methods

3. **Message Protocol** (`agent_messaging/protocol.py`):
   - Defines `AgentMessage`, `AgentRequest`, `AgentResponse`, `AgentNotification`
   - Message types and structures

### Base Agent Classes

1. **BaseAgentV3** (`agents/base_agent_v3.py`):
   - **Combined capabilities**: Agent messaging + MCP access
   - All current agents inherit from this
   - Provides:
     - `send_request()`: Send request to another agent
     - `send_notification()`: Broadcast notification
     - `read_file()`, `write_file()`: MCP file operations
     - `query_database()`: MCP database operations

2. **BaseAgent** (`agents/base_agent.py`):
   - Legacy base class (agent messaging only)
   - Deprecated in favor of BaseAgentV3

3. **BaseAgentV2** (`agents/base_agent_v2.py`):
   - Legacy base class (MCP access only)
   - Deprecated in favor of BaseAgentV3

## MCP Lifecycle Management

The system implements official MCP lifecycle management:

1. **Initialization Phase**:
   - Client sends `initialize` request with capabilities
   - Server responds with server capabilities
   - Capability negotiation occurs
   - Connection established

2. **Operation Phase**:
   - Tools can be called
   - Resources can be accessed
   - Normal operation

3. **Shutdown Phase**:
   - Client sends `shutdown` request
   - Server performs cleanup
   - Client sends `exit` notification
   - Connection closed

## Usage Example

### Starting the System

```python
# Initialize MCP Manager
mcp_manager = MultiAgentMCPManager()
await mcp_manager.initialize_all_servers()
mcp_access = mcp_manager.get_mcp_access()

# Initialize Agent Messaging
message_server = AgentMessageServer()

# Create agents
coordinator = CoordinatorAgent(
    agent_id="coordinator_agent",
    message_client=AgentMessageClient("coordinator_agent", message_server),
    mcp_access=mcp_access,
    llm_client=llm_client
)

# Generate application
result = await coordinator.generate_application(
    description="Daily Routine Tracker",
    requirements=["FR1: Routine management", "FR2: Recommendations"],
    project_name="DailyRoutineTracker"
)
```

### Agent Using MCP Tools

```python
# Code Agent writing a file via MCP
result = await self.write_file(
    path="generated_code/project/main.py",
    content="# Generated code..."
)

# Coordinator Agent saving prompt via MCP Database
await self.prompt_storage.save_prompt(
    project_name="MyProject",
    description="...",
    requirements=["..."]
)
```

## Key Files

### Core Agent Files
- `agents/coordinator.py`: Coordinator Agent
- `agents/planner_agent.py`: Planner Agent
- `agents/code_agent.py`: Code Agent
- `agents/test_agent.py`: Test Agent
- `agents/verifier_agent.py`: Verifier Agent
- `agents/base_agent_v3.py`: Base agent class with messaging + MCP

### MCP Framework Files
- `mcp/host.py`: MCP Host implementation
- `mcp/server_v2.py`: MCP Server implementation
- `mcp/client_v2.py`: MCP Client implementation
- `mcp/protocol_v2.py`: MCP protocol definitions
- `mcp/agent_mcp_access.py`: Agent access layer
- `mcp/multi_agent_mcp_manager.py`: MCP manager for multi-agent system
- `mcp/external_servers/`: External MCP server implementations

### Agent Messaging Files
- `agent_messaging/server.py`: Message server
- `agent_messaging/client.py`: Message client
- `agent_messaging/protocol.py`: Message protocol definitions

### UI and Entry Points
- `ui/web_ui.py`: Streamlit web interface
- `main.py`: Main entry point
- `example_usage.py`: Programmatic usage example

## Summary

This multi-agent system demonstrates:

1. **Separation of Concerns**: Agent messaging for inter-agent communication, MCP for external tool access
2. **Official MCP Standard**: Implements JSON-RPC 2.0 based MCP with lifecycle management
3. **Modular Architecture**: Each agent has a specific role and clear responsibilities
4. **Tool Access via MCP**: Agents access filesystem, database, and APIs through standardized MCP interface
5. **Collaborative Workflow**: Coordinator orchestrates specialized agents in a sequential workflow
6. **Extensibility**: Easy to add new agents or MCP servers

The system successfully generates complete, executable software applications through the collaborative effort of specialized AI agents, all while maintaining clean separation between agent communication and external tool access.

