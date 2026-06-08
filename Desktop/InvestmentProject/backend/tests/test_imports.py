"""
Test script to verify all imports work correctly.
Run this to diagnose import issues.
"""

import sys
import os

print("=" * 60)
print("Import Test Script")
print("=" * 60)
print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version}")
print(f"Working directory: {os.getcwd()}")
print()

errors = []
warnings = []

# Test langchain_openai
print("Testing langchain_openai...")
try:
    from langchain_openai import ChatOpenAI
    print("  ✅ langchain_openai imported successfully")
    try:
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)
        print("  ✅ ChatOpenAI initialized successfully")
    except Exception as e:
        warnings.append(f"ChatOpenAI initialization: {e}")
        print(f"  ⚠️  ChatOpenAI initialization warning: {e}")
except ImportError as e:
    errors.append(f"langchain_openai: {e}")
    print(f"  ❌ langchain_openai import failed: {e}")
except Exception as e:
    errors.append(f"langchain_openai: {e}")
    print(f"  ❌ langchain_openai error: {e}")

print()

# Test langchain_core
print("Testing langchain_core...")
try:
    from langchain_core.prompts import ChatPromptTemplate
    print("  ✅ langchain_core.prompts imported successfully")
except ImportError as e:
    errors.append(f"langchain_core: {e}")
    print(f"  ❌ langchain_core import failed: {e}")
except Exception as e:
    errors.append(f"langchain_core: {e}")
    print(f"  ❌ langchain_core error: {e}")

print()

# Test joblib
print("Testing joblib...")
try:
    import joblib
    print(f"  ✅ joblib imported successfully (version: {joblib.__version__})")
    # Test loading a model
    try:
        model = joblib.load('property_price_model.joblib')
        print("  ✅ joblib.load() works correctly")
    except FileNotFoundError:
        warnings.append("Model file not found (this is OK if model hasn't been trained)")
        print("  ⚠️  Model file not found (expected if model not trained yet)")
    except Exception as e:
        warnings.append(f"Model loading: {e}")
        print(f"  ⚠️  Model loading warning: {e}")
except ImportError as e:
    errors.append(f"joblib: {e}")
    print(f"  ❌ joblib import failed: {e}")
except Exception as e:
    errors.append(f"joblib: {e}")
    print(f"  ❌ joblib error: {e}")

print()

# Test agent_tools
print("Testing agent_tools...")
try:
    from agent_tools import get_user_requirements, retrieve_comparables, compute_numeric_insights
    print("  ✅ agent_tools imported successfully")
except ImportError as e:
    errors.append(f"agent_tools: {e}")
    print(f"  ❌ agent_tools import failed: {e}")
except Exception as e:
    errors.append(f"agent_tools: {e}")
    print(f"  ❌ agent_tools error: {e}")

print()

# Test agent_pipeline
print("Testing agent_pipeline...")
try:
    import agent_pipeline
    print("  ✅ agent_pipeline imported successfully")
    if hasattr(agent_pipeline, 'run_investment_advisor'):
        print("  ✅ run_investment_advisor function available")
except ImportError as e:
    errors.append(f"agent_pipeline: {e}")
    print(f"  ❌ agent_pipeline import failed: {e}")
except Exception as e:
    errors.append(f"agent_pipeline: {e}")
    print(f"  ❌ agent_pipeline error: {e}")

print()
print("=" * 60)
print("Summary")
print("=" * 60)

if errors:
    print(f"❌ Found {len(errors)} import errors:")
    for error in errors:
        print(f"  - {error}")
    print()
    print("To fix, try:")
    print("  1. Activate virtual environment: source venv/bin/activate")
    print("  2. Reinstall packages: pip install -r requirements.txt")
    print("  3. Make sure your IDE is using the venv Python interpreter")
else:
    print("✅ All imports successful!")

if warnings:
    print(f"\n⚠️  {len(warnings)} warnings:")
    for warning in warnings:
        print(f"  - {warning}")

print()


