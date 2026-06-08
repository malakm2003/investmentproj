"""
User model for the database.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from app.database import engine

# Create declarative base
Base = declarative_base()


class User(Base):
    """User model representing users in the database."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    subscription_tier = Column(String, default="free")  # "free" or "pro"
    queries_used = Column(Integer, default=0)
    queries_limit = Column(Integer, default=10)  # 10 for free, unlimited for pro
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Investment preferences
    budget_min = Column(Integer, nullable=True)
    budget_max = Column(Integer, nullable=True)
    preferred_neighborhoods = Column(JSON, default=list)  # List of strings
    risk_tolerance = Column(String, default="medium")  # "low", "medium", "high"
    investment_type = Column(String, default="any")  # "rental", "flip", "long_term", "any"
    
    # Saved data
    saved_listings = Column(JSON, default=list)  # List of property IDs
    saved_conversations = Column(JSON, default=list)  # List of conversation objects


# Create tables
def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)

