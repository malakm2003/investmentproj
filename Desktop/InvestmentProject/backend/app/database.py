"""
Database connection and session management.
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool
from typing import Generator
from app.config import DB_URL
import logging

logger = logging.getLogger(__name__)

# Create database engine with connection pooling and timeout settings
# Try to add timeout settings, but make it work for different database types
connect_args = {}
try:
    # PostgreSQL-specific timeout settings
    if "postgresql" in DB_URL.lower() or "postgres" in DB_URL.lower():
        connect_args = {
            "connect_timeout": 5,  # 5 second connection timeout
        }
    # Add other database-specific settings here if needed
except Exception:
    pass  # If timeout settings fail, continue without them

# Create engine with optimized settings
engine = create_engine(
    DB_URL,
    pool_pre_ping=True,  # Verify connections before using them
    pool_recycle=300,    # Recycle connections after 5 minutes (shorter for faster recovery)
    pool_size=5,         # Limit pool size
    max_overflow=10,     # Allow overflow connections
    echo=False,          # Don't echo SQL (set to True for debugging)
    connect_args=connect_args if connect_args else {}
)

# Add event listener to log slow queries (for debugging)
@event.listens_for(engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    context._query_start_time = __import__('time').time()

@event.listens_for(engine, "after_cursor_execute")
def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    total = __import__('time').time() - context._query_start_time
    if total > 1.0:  # Log queries taking more than 1 second
        logger.warning(f"Slow query detected ({total:.2f}s): {statement[:100]}")

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function to get database session.
    Yields a database session and closes it after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Export engine for use in other modules (like property queries)
__all__ = ["engine", "get_db", "SessionLocal"]

