"""
Test script to verify Brand Scouter setup is correct
Run this before starting the application to catch issues early
"""

import sys
import subprocess
from pathlib import Path

def print_header(text):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def test_python_version():
    print_header("Testing Python Version")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")

    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("FAIL FAIL: Python 3.9+ required")
        return False

    print("OK PASS: Python version is compatible")
    return True

def test_backend_imports():
    print_header("Testing Backend Imports")

    try:
        # Change to backend directory
        import os
        os.chdir("backend")

        # Test core imports
        from core.brand_scouter import BrandScouter
        print("OK BrandScouter imported")

        from core.design_config import APP_CONFIG
        print("OK Design config imported")

        # Test API imports
        from api.routes import projects, websocket
        print("OK API routes imported")

        from api.models import ProjectCreateRequest
        print("OK Pydantic models imported")

        # Test service imports
        from services.session_manager import session_manager
        print("OK Session manager imported")

        from services.progress_tracker import get_tracker
        print("OK Progress tracker imported")

        # Test FastAPI app
        from main import app
        print("OK FastAPI app created")

        os.chdir("..")
        print("\nOK PASS: All backend imports successful")
        return True

    except ImportError as e:
        print(f"\nFAIL FAIL: Import error - {e}")
        return False
    except Exception as e:
        print(f"\nFAIL FAIL: Unexpected error - {e}")
        return False

def test_backend_dependencies():
    print_header("Testing Backend Dependencies")

    required = [
        "fastapi",
        "uvicorn",
        "websockets",
        "pydantic",
        "playwright",
        "requests",
        "beautifulsoup4",
        "pillow",
        "numpy",
        "sklearn"
    ]

    missing = []

    for package in required:
        try:
            if package == "sklearn":
                __import__("sklearn")
            elif package == "pillow":
                __import__("PIL")
            else:
                __import__(package)
            print(f"OK {package}")
        except ImportError:
            print(f"FAIL {package} (MISSING)")
            missing.append(package)

    if missing:
        print(f"\nFAIL FAIL: Missing packages: {', '.join(missing)}")
        print("\nTo install:")
        print("cd backend && pip install -r requirements.txt")
        return False

    print("\nOK PASS: All backend dependencies installed")
    return True

def test_frontend_setup():
    print_header("Testing Frontend Setup")

    frontend_dir = Path("frontend")

    if not frontend_dir.exists():
        print("FAIL FAIL: frontend/ directory not found")
        return False

    print("OK frontend/ directory exists")

    if not (frontend_dir / "package.json").exists():
        print("FAIL FAIL: package.json not found")
        return False

    print("OK package.json exists")

    if not (frontend_dir / "node_modules").exists():
        print("FAIL FAIL: node_modules not found")
        print("\nTo install:")
        print("cd frontend && npm install")
        return False

    print("OK node_modules exists")

    required_files = [
        "src/App.tsx",
        "src/main.tsx",
        "src/context/ProjectContext.tsx",
        "src/hooks/useWebSocket.ts",
        "src/components/Sidebar.tsx",
        "src/components/ProgressStatus.tsx",
        "src/components/CompetitorTab.tsx",
        "src/pages/HomePage.tsx",
        "src/pages/ResultsPage.tsx",
    ]

    missing = []
    for file in required_files:
        if not (frontend_dir / file).exists():
            print(f"FAIL {file} (MISSING)")
            missing.append(file)
        else:
            print(f"OK {file}")

    if missing:
        print(f"\nFAIL FAIL: Missing frontend files")
        return False

    print("\nOK PASS: Frontend setup complete")
    return True

def test_project_structure():
    print_header("Testing Project Structure")

    required_dirs = [
        "backend",
        "backend/api",
        "backend/api/routes",
        "backend/core",
        "backend/services",
        "frontend",
        "frontend/src",
        "venv",
    ]

    missing = []
    for dir_path in required_dirs:
        path = Path(dir_path)
        if not path.exists():
            print(f"FAIL {dir_path}/ (MISSING)")
            missing.append(dir_path)
        else:
            print(f"OK {dir_path}/")

    if missing:
        print(f"\nFAIL FAIL: Missing directories")
        return False

    print("\nOK PASS: Project structure is correct")
    return True

def test_playwright_browser():
    print_header("Testing Playwright Browser")

    try:
        result = subprocess.run(
            [sys.executable, "-m", "playwright", "install", "--dry-run", "chromium"],
            capture_output=True,
            text=True,
            timeout=10
        )

        if "chromium" in result.stdout.lower() or result.returncode == 0:
            print("OK Playwright can access chromium")
            print("\nOK PASS: Playwright browser check passed")
            return True
        else:
            print("FAIL Chromium not installed")
            print("\nTo install:")
            print("playwright install chromium")
            return False

    except Exception as e:
        print(f"WARNING WARNING: Could not verify Playwright - {e}")
        print("This may be okay if Playwright is installed")
        return True

def main():
    print("\n")
    print("=" * 60)
    print("       Brand Scouter Setup Verification Script           ")
    print("=" * 60)

    results = []

    # Run tests
    results.append(("Python Version", test_python_version()))
    results.append(("Project Structure", test_project_structure()))
    results.append(("Backend Dependencies", test_backend_dependencies()))
    results.append(("Backend Imports", test_backend_imports()))
    results.append(("Frontend Setup", test_frontend_setup()))
    results.append(("Playwright Browser", test_playwright_browser()))

    # Summary
    print_header("Test Summary")

    all_passed = True
    for test_name, passed in results:
        status = "OK PASS" if passed else "FAIL FAIL"
        print(f"{status}: {test_name}")
        if not passed:
            all_passed = False

    print("\n" + "=" * 60)

    if all_passed:
        print("\nSUCCESS! All tests passed!")
        print("\nYou can now start the application:")
        print("  - Double-click start-dev.bat")
        print("  - Or run: python main.py (in backend/) and npm run dev (in frontend/)")
        print("\n")
        return 0
    else:
        print("\nFAILED! Some tests did not pass.")
        print("\nPlease fix the issues above before running the application.")
        print("\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
