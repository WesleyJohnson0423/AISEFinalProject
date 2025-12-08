# AI Coder - Multi-Agent System with MCP

## Project Description

This is a multi-agent system that uses Model Context Protocol (MCP) to generate complete software applications. The system receives software descriptions and requirements through a user interface, then generates executable code and corresponding test cases.

## Project Objectives

According to SWE 270P Final Project requirements, this project implements:

1. **Multi-Agent System with MCP Integration**: Designed and implemented a multi-agent system using MCP for communication
2. **User Interface**: Receives software descriptions and requirements, returns executable code and test cases
3. **LLM Usage Tracking**: Tracks and reports LLM usage, including API call counts and token usage

## Project Structure

```
AISE_FinalProject/
├── agents/              # Multi-agent system
│   ├── __init__.py
│   ├── base_agent.py    # Base Agent class
│   ├── code_agent.py    # Code generation Agent
│   ├── test_agent.py    # Test generation Agent
│   ├── coordinator.py   # Coordinator Agent
│   ├── planner_agent.py  # Planner Agent
│   └── verifier_agent.py # Verifier Agent
├── mcp/                 # MCP protocol implementation
│   ├── __init__.py
│   ├── protocol.py      # MCP protocol definition
│   ├── server.py        # MCP server
│   └── client.py        # MCP client
├── ui/                  # User interface
│   ├── __init__.py
│   └── web_ui.py        # Web UI implementation
├── tracking/            # LLM usage tracking
│   ├── __init__.py
│   └── usage_tracker.py # Usage tracker
├── utils/               # Utility functions
│   ├── __init__.py
│   └── llm_client.py    # LLM client wrapper
├── config.py            # Configuration file
├── main.py              # Main program entry point
└── requirements.txt     # Dependencies
```

## Installation and Running

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables:
Create a `.env` file and add:
```
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o
```

3. Run the application:
```bash
python main.py
```

Or use Streamlit UI:
```bash
streamlit run ui/web_ui.py
```

## Usage Instructions

1. After starting the application, enter software description and requirements in the UI
2. The system will use the multi-agent system to generate code and test cases
3. View the generated code and test cases
4. View LLM usage statistics

## Example Project

This project uses "Daily Routine Tracker" as an example:
- A personalized software application that helps users track and optimize their daily routines and habits
- Users can input their routines
- The software provides personalized improvement recommendations
- Includes progress tracking and reminder features

## Contributors

Please add your name and student ID in comments at the top of code files.

## License

This project is a course assignment project.
