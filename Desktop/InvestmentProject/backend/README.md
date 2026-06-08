# Backend Structure

This backend has been reorganized from a monolithic `api.py` file into a modular structure.

## Directory Structure

```
backend/
├── app/
│   ├── main.py                # FastAPI app entrypoint
│   ├── config.py              # Settings and environment variables
│   ├── database.py            # DB connection and session management
│   │
│   ├── schemas/               # Pydantic request/response models
│   │   ├── __init__.py
│   │   ├── advisor_schema.py
│   │   ├── auth_schema.py
│   │   ├── property_schema.py
│   │   ├── calculator_schema.py
│   │   └── report_schema.py
│   │
│   ├── routes/                # API endpoints
│   │   ├── __init__.py
│   │   ├── advisor.py
│   │   ├── auth.py
│   │   ├── property_routes.py
│   │   ├── calculator.py
│   │   └── report.py
│   │
│   ├── utils/                 # Helper functions
│   │   ├── __init__.py
│   │   ├── llm_utils.py
│   │   └── property_utils.py
│   │
│   └── models/                # SQLAlchemy ORM models (to be created)
│       ├── __init__.py
│       └── user.py
│
└── tests/                     # Test files (moved from root)
    ├── test_api.py
    ├── test_agent.py
    ├── test_imports.py
    └── test.py
```

## Setup Notes

### Running the Backend

The original `api.py` is still in the root directory. To migrate:

1. **Move test files**: Test files should be moved to `backend/tests/`
2. **Update imports**: Routes need to import from the new structure
3. **User Auth**: The `user_auth.py` file should be split into:
   - `backend/app/models/user.py` - User ORM model
   - `backend/app/utils/auth_utils.py` - Authentication utilities

### Import Paths

Routes reference modules at the project root (like `agent_pipeline`, `agent_tools`, etc.). These work because:
- Project root is added to `sys.path` in route files
- Existing modules remain in root directory

### Next Steps

1. Complete route files (auth, property_routes, calculator, report)
2. Move/copy `user_auth.py` content to models and utils
3. Move test files to `backend/tests/`
4. Update start scripts to use `backend/app/main.py`
5. Test all endpoints

## Files Created

✅ Core structure:
- `app/main.py` - FastAPI app
- `app/config.py` - Configuration
- `app/database.py` - Database connection

✅ Schemas:
- All Pydantic models extracted from api.py

✅ Utils:
- LLM utilities
- Property utilities

✅ Routes:
- Advisor routes (partially)

⏳ Still need:
- Complete all route files
- Organize user_auth.py into models/utils
- Move test files
- Create __init__.py files where needed





