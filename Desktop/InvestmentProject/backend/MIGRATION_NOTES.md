# Migration Notes

## What Has Been Created

### ✅ Complete Structure
- **backend/app/config.py** - All configuration settings
- **backend/app/database.py** - Database connection and session management
- **backend/app/main.py** - FastAPI app entrypoint with router setup

### ✅ Schemas (All Pydantic Models)
- **backend/app/schemas/advisor_schema.py** - UserProfile, PropertyRecommendation, ActionStep, AdvisorResponse
- **backend/app/schemas/auth_schema.py** - UserSignup, UserLogin, UserResponse, TokenResponse, UserUpdate
- **backend/app/schemas/property_schema.py** - Property, PropertyListResponse
- **backend/app/schemas/calculator_schema.py** - YieldCalculatorRequest, YieldCalculatorResponse
- **backend/app/schemas/report_schema.py** - ReportGenerateRequest, ReportGenerateResponse

### ✅ Utils
- **backend/app/utils/llm_utils.py** - LLM response parsing functions
- **backend/app/utils/property_utils.py** - Property parsing and database query functions

### ✅ Routes (Started)
- **backend/app/routes/advisor.py** - Advisor endpoint (complete)

## What Still Needs to Be Done

### ⏳ Routes to Complete

1. **backend/app/routes/auth.py** - Extract auth endpoints from api.py (lines 744-894)
2. **backend/app/routes/property_routes.py** - Extract property endpoints from api.py (lines 899-1150)
3. **backend/app/routes/calculator.py** - Extract calculator endpoint from api.py (lines 1153-1207)
4. **backend/app/routes/report.py** - Extract report endpoint from api.py (lines 1210-1332)

### ⏳ User Auth Organization

The `user_auth.py` file should be split:
- **backend/app/models/user.py** - User ORM model (from user_auth.py lines 33-56)
- **backend/app/utils/auth_utils.py** - Auth utilities (from user_auth.py lines 65-157)

Note: Currently routes can import from the existing `user_auth.py` file at the root.

### ⏳ Test Files

Test files have been copied to `backend/tests/`. Update import paths in tests if needed.

## How Routes Should Be Structured

Each route file should:
1. Import necessary dependencies
2. Create an `APIRouter()` instance
3. Define endpoints as router functions
4. Export the router

Example pattern:
```python
from fastapi import APIRouter
router = APIRouter()

@router.get("/endpoint")
async def my_endpoint():
    return {"message": "Hello"}
```

## Running the New Backend

Once routes are complete, you can run:

```bash
cd backend
python -m app.main
```

Or:
```bash
uvicorn app.main:app --reload
```

The original `api.py` can remain as a reference or be removed after migration is complete.





