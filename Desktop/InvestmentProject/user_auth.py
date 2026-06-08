"""
User authentication and management utilities.
"""

import os
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from dotenv import load_dotenv

load_dotenv()

# JWT Settings
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 days

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Database setup
DB_URL = os.getenv("DB_URL", "postgresql://malak.abdelhamid@localhost:5432/real_estate")
engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# User Model
class User(Base):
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
    Base.metadata.create_all(bind=engine)


# Password utilities
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    # Bcrypt has a 72 byte limit, truncate if necessary
    if len(password.encode('utf-8')) > 72:
        password = password[:72]
    return pwd_context.hash(password)


# JWT utilities
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


# Database utilities
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, email: str, name: str, password: str) -> User:
    hashed_password = get_password_hash(password)
    db_user = User(
        email=email,
        name=name,
        hashed_password=hashed_password,
        subscription_tier="free",
        queries_limit=10
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user_subscription(db: Session, user_id: int, tier: str) -> User:
    user = get_user_by_id(db, user_id)
    if user:
        user.subscription_tier = tier
        user.queries_limit = 999999 if tier == "pro" else 10
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
    return user


def increment_query_count(db: Session, user_id: int):
    user = get_user_by_id(db, user_id)
    if user:
        user.queries_used += 1
        db.commit()


def check_query_limit(db: Session, user_id: int) -> bool:
    """Check if user has queries remaining. Returns True if can query."""
    user = get_user_by_id(db, user_id)
    if not user:
        return False
    if user.subscription_tier == "pro":
        return True
    return user.queries_used < user.queries_limit


# Initialize database on import
init_db()

