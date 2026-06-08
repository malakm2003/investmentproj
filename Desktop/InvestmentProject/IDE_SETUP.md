# IDE Setup Guide for Import Issues

If you're experiencing import errors for `langchain_openai` or `joblib` in your IDE, follow these steps:

## Quick Fix

1. **Run the setup script:**
   ```bash
   source venv/bin/activate
   ./setup_imports.sh
   ```

2. **Or manually reinstall:**
   ```bash
   source venv/bin/activate
   pip install --upgrade langchain==1.1.0 langchain-core==1.1.0 langchain-openai==1.1.0 joblib==1.5.2
   ```

## IDE-Specific Instructions

### VS Code

1. Open Command Palette (`Cmd+Shift+P` on Mac, `Ctrl+Shift+P` on Windows)
2. Type "Python: Select Interpreter"
3. Choose: `./venv/bin/python` or `./venv/bin/python3`
4. Reload window: "Developer: Reload Window"

### PyCharm

1. Go to `File` → `Settings` → `Project` → `Python Interpreter`
2. Click the gear icon → `Add...`
3. Select `Existing environment`
4. Browse to: `venv/bin/python`
5. Click `OK` and apply

### Cursor

1. Open Command Palette (`Cmd+Shift+P`)
2. Type "Python: Select Interpreter"
3. Choose the venv interpreter
4. Reload the window

## Verify Installation

Run the test script:
```bash
source venv/bin/activate
python test_imports.py
```

You should see:
```
✅ All imports successful!
```

## Common Issues

### Issue: "ModuleNotFoundError: No module named 'langchain_openai'"

**Solution:**
```bash
source venv/bin/activate
pip install langchain-openai==1.1.0
```

### Issue: "ModuleNotFoundError: No module named 'joblib'"

**Solution:**
```bash
source venv/bin/activate
pip install joblib==1.5.2
```

### Issue: IDE shows errors but terminal works

**Solution:** Your IDE is using a different Python interpreter. Follow the IDE-specific instructions above to select the venv interpreter.

## Verify Your Environment

Check which Python your IDE is using:
```python
import sys
print(sys.executable)
```

It should show: `/path/to/InvestmentProject/venv/bin/python`

If it shows a different path, your IDE is not using the virtual environment!


