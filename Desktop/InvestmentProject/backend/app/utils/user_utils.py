"""
User database utility functions.
"""
from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.auth_utils import get_password_hash
from datetime import datetime


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get a user by email address (case-insensitive)."""
    # Normalize email: lowercase and strip whitespace
    email = email.lower().strip()
    if not email:
        return None
    
    # Since emails are stored in lowercase, use exact match for better performance
    # This avoids the need for ilike which can be slow without proper indexes
    try:
        # Use exact match (faster, since emails are normalized when stored)
        # This should use the index on the email column if it exists
        user = db.query(User).filter(User.email == email).limit(1).first()
        return user
    except Exception as e:
        print(f"❌ Error querying user by email: {type(e).__name__}: {str(e)}")
        import traceback
        print(traceback.format_exc())
        # Try to rollback any transaction issues
        try:
            db.rollback()
        except:
            pass
        return None


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Get a user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, email: str, name: str, password: str) -> User:
    """Create a new user in the database."""
    try:
        # Normalize email: lowercase and strip whitespace
        email = email.lower().strip()
        name = name.strip()
        
        # Double-check email doesn't exist (case-insensitive)
        existing = db.query(User).filter(User.email.ilike(email)).first()
        if existing:
            print(f"⚠️ Duplicate email detected in create_user: {email} (existing user ID: {existing.id})")
            raise ValueError("Email already registered")
        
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
        print(f"✅ Successfully created user: {db_user.id} with email: {db_user.email}")
        return db_user
    except ValueError:
        # Re-raise ValueError (already handled)
        raise
    except Exception as e:
        db.rollback()
        # Check if it's a unique constraint violation
        from sqlalchemy.exc import IntegrityError
        if isinstance(e, IntegrityError):
            # Check if it's a duplicate email error
            error_str = str(e.orig) if hasattr(e, 'orig') else str(e)
            print(f"⚠️ IntegrityError during user creation: {error_str}")
            if 'email' in error_str.lower() or 'unique' in error_str.lower():
                # Try to find the existing user to provide better error message
                existing = db.query(User).filter(User.email.ilike(email)).first()
                if existing:
                    print(f"⚠️ Found existing user with email: {email} (ID: {existing.id}, stored email: {existing.email})")
                raise ValueError("Email already registered")
        print(f"❌ Unexpected error creating user: {type(e).__name__}: {str(e)}")
        raise e


def update_user_subscription(db: Session, user_id: int, tier: str) -> User:
    """Update a user's subscription tier."""
    user = get_user_by_id(db, user_id)
    if user:
        user.subscription_tier = tier
        user.queries_limit = 999999 if tier == "pro" else 10
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
    return user


def increment_query_count(db: Session, user_id: int):
    """Increment the query count for a user."""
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

