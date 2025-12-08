"""
Quick test script for generated applications
Author: [Your Name]
Student ID: [Your Student ID]

This script helps quickly test generated applications.
"""

import os
import sys
import subprocess
import time

def test_generated_app(project_name="Daily Routine Tracker"):
    """Test a generated application"""
    
    code_dir = f"generated_code/{project_name}"
    test_dir = f"generated_tests/{project_name}"
    
    print("=" * 60)
    print(f"Testing Generated Application: {project_name}")
    print("=" * 60)
    
    # Check if directories exist
    if not os.path.exists(code_dir):
        print(f"❌ Error: {code_dir} not found!")
        return False
    
    if not os.path.exists(test_dir):
        print(f"⚠️  Warning: {test_dir} not found. Tests may not be available.")
    
    # Step 1: Check dependencies
    print("\n[Step 1] Checking dependencies...")
    requirements_file = os.path.join(code_dir, "requirements.txt")
    if os.path.exists(requirements_file):
        print(f"   Found requirements.txt")
        print("   Install dependencies with: pip install -r requirements.txt")
    else:
        print("   ⚠️  No requirements.txt found")
    
    # Step 2: Check main files
    print("\n[Step 2] Checking main files...")
    main_file = os.path.join(code_dir, "main.py")
    if os.path.exists(main_file):
        print(f"   ✅ Found main.py")
    else:
        print(f"   ❌ main.py not found!")
        return False
    
    # Step 3: Check test files
    print("\n[Step 3] Checking test files...")
    if os.path.exists(test_dir):
        test_files = [f for f in os.listdir(test_dir) if f.startswith("test_")]
        if test_files:
            print(f"   ✅ Found {len(test_files)} test file(s)")
            for tf in test_files:
                print(f"      - {tf}")
        else:
            print("   ⚠️  No test files found")
    else:
        print("   ⚠️  Test directory not found")
    
    # Step 4: Instructions
    print("\n" + "=" * 60)
    print("Testing Instructions:")
    print("=" * 60)
    print(f"\n1. Navigate to the application directory:")
    print(f"   cd \"{code_dir}\"")
    
    print(f"\n2. Install dependencies:")
    print(f"   pip install -r requirements.txt")
    
    print(f"\n3. Run the application:")
    print(f"   python main.py")
    print(f"   Then open http://127.0.0.1:5000 in your browser")
    
    if os.path.exists(test_dir):
        print(f"\n4. Run automated tests (in a new terminal):")
        print(f"   cd \"{test_dir}\"")
        print(f"   pytest -v")
    
    print("\n" + "=" * 60)
    print("For detailed testing guide, see TESTING_GUIDE.md")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    # Get project name from command line or use default
    project_name = sys.argv[1] if len(sys.argv) > 1 else "Daily Routine Tracker"
    test_generated_app(project_name)

