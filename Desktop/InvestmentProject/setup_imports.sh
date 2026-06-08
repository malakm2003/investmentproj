#!/bin/bash
# Setup script to ensure all packages are properly installed

echo "=========================================="
echo "Setting up Python environment"
echo "=========================================="

# Activate virtual environment
source venv/bin/activate

echo "1. Upgrading pip..."
pip install --upgrade pip

echo ""
echo "2. Installing/upgrading langchain packages..."
pip install --upgrade langchain==1.1.0 langchain-core==1.1.0 langchain-openai==1.1.0

echo ""
echo "3. Installing/upgrading joblib..."
pip install --upgrade joblib==1.5.2

echo ""
echo "4. Verifying installations..."
python -c "
import sys
print(f'Python: {sys.executable}')
print()

try:
    from langchain_openai import ChatOpenAI
    print('✅ langchain_openai installed')
except Exception as e:
    print(f'❌ langchain_openai error: {e}')

try:
    import joblib
    print(f'✅ joblib installed (version: {joblib.__version__})')
except Exception as e:
    print(f'❌ joblib error: {e}')

try:
    from langchain_core.prompts import ChatPromptTemplate
    print('✅ langchain_core installed')
except Exception as e:
    print(f'❌ langchain_core error: {e}')
"

echo ""
echo "=========================================="
echo "Setup complete!"
echo "=========================================="
echo ""
echo "If you're using an IDE (VS Code, PyCharm, etc.), make sure to:"
echo "1. Select the Python interpreter: venv/bin/python"
echo "2. Reload the IDE window"
echo "3. Run: python test_imports.py"


