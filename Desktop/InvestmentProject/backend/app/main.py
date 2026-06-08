"""
FastAPI application entrypoint.
"""
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
# Also add backend directory to path for relative imports
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.config import API_TITLE, API_DESCRIPTION, API_VERSION, CORS_ORIGINS
from app.database import get_db

# Import routes
from app.routes import advisor, auth, property_routes, calculator, report, chat

# Import models to ensure tables are created
from app.models.user import init_db
from app.models.chat import Chat, ChatMessage  # Import to register with Base

# Create FastAPI app
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION
)


@app.on_event("startup")
async def startup_event():
    """Initialize database tables on application startup."""
    init_db()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(advisor.router, prefix="/advisor", tags=["advisor"])
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(property_routes.router, prefix="/properties", tags=["properties"])
app.include_router(calculator.router, prefix="/calculator", tags=["calculator"])
app.include_router(report.router, prefix="/report", tags=["reports"])
app.include_router(chat.router, prefix="/chats", tags=["chats"])

# Root endpoint - redirect to docs
@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint - redirects to API documentation."""
    return RedirectResponse(url="/docs")

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "investment-advisor-api"}

@app.get("/health/db")
async def health_check_db(db: Session = Depends(get_db)):
    """Database health check endpoint."""
    try:
        from sqlalchemy import text
        result = db.execute(text("SELECT 1")).scalar()
        user_count = db.execute(text("SELECT COUNT(*) FROM users")).scalar()
        return {
            "status": "healthy",
            "database": "connected",
            "user_count": user_count
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "error",
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

