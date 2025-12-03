#!/usr/bin/env python3
"""
Helper script for publishing NeuroFlow to PyPI.
"""

import subprocess
import sys
import os


def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n=== {description} ===")
    print(f"Running: {cmd}")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"ERROR: {description} failed!")
        print(f"STDOUT: {result.stdout}")
        print(f"STDERR: {result.stderr}")
        return False
    
    print(f"SUCCESS: {description} completed")
    if result.stdout:
        print(f"Output: {result.stdout}")
    return True


def main():
    """Main publishing workflow."""
    print("NeuroFlow Publishing Helper")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists("neuroflow.py"):
        print("ERROR: neuroflow.py not found. Run this script from the project root.")
        sys.exit(1)
    
    # Step 1: Run tests
    if not run_command("python -m pytest test_neuroflow.py -v", "Running tests"):
        print("Tests failed! Fix issues before publishing.")
        sys.exit(1)
    
    # Step 2: Clean previous builds
    run_command("rmdir /s /q build dist neuroflow.egg-info 2>nul || echo No previous builds found", "Cleaning previous builds")
    
    # Step 3: Build package
    if not run_command("python setup.py sdist bdist_wheel", "Building package"):
        sys.exit(1)
    
    # Step 4: Check package
    if not run_command("python -m twine check dist/*", "Checking package"):
        print("Package check failed! Install twine: pip install twine")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("READY TO PUBLISH!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Test upload to TestPyPI:")
    print("   python -m twine upload --repository testpypi dist/*")
    print("\n2. If test upload works, upload to PyPI:")
    print("   python -m twine upload dist/*")
    print("\n3. Install and test:")
    print("   pip install neuroflow")
    print("\nMake sure you have:")
    print("- Updated version in setup.py and neuroflow.py")
    print("- Updated CHANGELOG in README.md")
    print("- Committed all changes to git")
    print("- Created a git tag for the version")


if __name__ == "__main__":
    main()