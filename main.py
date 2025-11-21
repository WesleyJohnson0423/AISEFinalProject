"""
Main Entry Point for AI Coder
Author: [Your Name]
Student ID: [Your Student ID]

This is the main entry point for the AI Coder application.
It can be run as a Streamlit app or as a command-line tool.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    # Directly import and run Streamlit
    # This avoids subprocess issues on Windows
    import streamlit.web.cli as stcli
    
    # Set up arguments for Streamlit
    sys.argv = ["streamlit", "run", "ui/web_ui.py", "--server.headless", "true"]
    
    print("Starting Streamlit UI...")
    print("If you encounter issues, use: streamlit run ui/web_ui.py")
    print("=" * 50)
    
    # Run Streamlit
    stcli.main()

