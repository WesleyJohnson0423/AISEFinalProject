"""
Configuration file for AI Coder project
Author: [Your Name]
Student ID: [Your Student ID]
"""

import os
from dotenv import load_dotenv

load_dotenv()

# LLM Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # openai, anthropic, or local
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")  # Using gpt-4o for better code generation
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-opus-20240229")

# MCP Configuration
MCP_HOST = os.getenv("MCP_HOST", "localhost")
MCP_PORT = int(os.getenv("MCP_PORT", "8000"))

# Agent Configuration
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "10"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))

# Output Configuration
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./generated_code")
TEST_OUTPUT_DIR = os.getenv("TEST_OUTPUT_DIR", "./generated_tests")

# UI Configuration
UI_PORT = int(os.getenv("UI_PORT", "8501"))
UI_HOST = os.getenv("UI_HOST", "localhost")

