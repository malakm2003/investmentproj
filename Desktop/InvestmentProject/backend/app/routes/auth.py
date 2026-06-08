"""
Authentication endpoints.
"""
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import EmailStr
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user_schema import UserSignup, UserLogin, UserResponse, TokenResponse, UserUpdate, PasswordChange
from datetime import datetime
from app.utils.auth_utils import verify_password, create_access_token, decode_access_token
from app.utils.user_utils import (
    get_user_by_email, get_user_by_id, create_user, update_user_subscription
)

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Get current authenticated user from JWT token."""
    print(f"[AUTH] get_current_user called with token: {token[:20] if token else 'None'}...")
    if not token:
        print("[AUTH] No token provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_access_token(token)
    if payload is None:
        print(f"[AUTH] Token decode failed for token: {token[:20]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id: int = payload.get("sub")
    if user_id is None:
        print(f"[AUTH] No user_id in token payload: {payload}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
    user = get_user_by_id(db, user_id)
    if user is None:
        print(f"[AUTH] User not found for user_id: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    print(f"[AUTH] Successfully authenticated user: {user.email}")
    return user


@router.post("/signup", response_model=TokenResponse)
async def signup(user_data: UserSignup, db: Session = Depends(get_db)):
    """Create a new user account."""
    try:
        # Normalize email for checking
        normalized_email = user_data.email.lower().strip()
        
        # Validate email is not empty after normalization
        if not normalized_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email cannot be empty"
            )
        
        # Check if user already exists (case-insensitive check)
        existing_user = get_user_by_email(db, normalized_email)
        if existing_user:
            print(f"⚠️ User signup attempt with existing email: {normalized_email} (existing user ID: {existing_user.id})")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        print(f"✅ Creating new user with email: {normalized_email}")
        # Create user (email normalization happens inside create_user)
        user = create_user(db, normalized_email, user_data.name, user_data.password)
        
        # Verify user was created
        if not user or not user.id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user"
            )
        
        # Create access token
        access_token = create_access_token(data={"sub": user.id})
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=user.id,
                email=user.email,
                name=user.name,
                subscription_tier=user.subscription_tier,
                queries_used=user.queries_used,
                queries_limit=user.queries_limit,
                budget_min=user.budget_min,
                budget_max=user.budget_max,
                preferred_neighborhoods=user.preferred_neighborhoods or [],
                risk_tolerance=user.risk_tolerance,
                investment_type=user.investment_type,
                saved_listings=user.saved_listings or [],
                saved_conversations=user.saved_conversations or []
            )
        )
    except HTTPException:
        raise
    except ValueError as e:
        # Handle ValueError from create_user (e.g., duplicate email)
        if "already registered" in str(e).lower():
            # Double-check what's in the database for debugging
            all_users = db.query(User).all()
            print(f"📋 All users in database: {[(u.id, u.email) for u in all_users]}")
            similar_emails = db.query(User).filter(User.email.ilike(f"%{normalized_email}%")).all()
            if similar_emails:
                print(f"🔍 Found similar emails: {[u.email for u in similar_emails]}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered. Please use a different email or try logging in."
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"❌ Error creating user: {e}")
        print(error_details)
        # Check if it's actually a duplicate email issue
        from sqlalchemy.exc import IntegrityError
        if isinstance(e, IntegrityError):
            error_str = str(e.orig) if hasattr(e, 'orig') else str(e)
            if 'email' in error_str.lower() or 'unique' in error_str.lower():
                # Query database to see what emails exist
                all_users = db.query(User).all()
                print(f"📋 All users in database: {[(u.id, u.email) for u in all_users]}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered. Please use a different email or try logging in."
                )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create user: {str(e)}"
        )


@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login and get access token."""
    import time
    start_time = time.time()
    
    try:
        # Normalize email (OAuth2 uses 'username' field for email)
        normalized_email = form_data.username.lower().strip()
        print(f"[LOGIN] Started at {time.time() - start_time:.3f}s - Email: {normalized_email}")
        
        # Validate inputs
        if not normalized_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is required",
            )
        
        if not form_data.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password is required",
            )
        
        # Get user from database
        query_start = time.time()
        try:
            user = get_user_by_email(db, normalized_email)
            query_elapsed = time.time() - query_start
            print(f"[LOGIN] User query took {query_elapsed:.3f}s (total: {time.time() - start_time:.3f}s)")
        except Exception as db_error:
            query_elapsed = time.time() - query_start
            print(f"[LOGIN] ❌ Database query error after {query_elapsed:.3f}s: {type(db_error).__name__}: {str(db_error)}")
            import traceback
            print(traceback.format_exc())
            # Try to rollback
            try:
                db.rollback()
            except:
                pass
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database connection error. Please try again.",
            )
        
        if not user:
            print(f"[LOGIN] User not found (total: {time.time() - start_time:.3f}s)")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Verify password
        pwd_start = time.time()
        try:
            password_valid = verify_password(form_data.password, user.hashed_password)
            pwd_elapsed = time.time() - pwd_start
            print(f"[LOGIN] Password verification took {pwd_elapsed:.3f}s (total: {time.time() - start_time:.3f}s)")
        except Exception as pwd_error:
            pwd_elapsed = time.time() - pwd_start
            print(f"[LOGIN] ❌ Password verification error after {pwd_elapsed:.3f}s: {type(pwd_error).__name__}: {str(pwd_error)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Password verification failed. Please try again.",
            )
        
        if not password_valid:
            print(f"[LOGIN] Password invalid (total: {time.time() - start_time:.3f}s)")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create access token
        token_start = time.time()
        access_token = create_access_token(data={"sub": user.id})
        token_elapsed = time.time() - token_start
        print(f"[LOGIN] Token creation took {token_elapsed:.3f}s (total: {time.time() - start_time:.3f}s)")
        
        # Build response
        response_start = time.time()
        response = TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=user.id,
                email=user.email,
                name=user.name,
                subscription_tier=user.subscription_tier,
                queries_used=user.queries_used,
                queries_limit=user.queries_limit,
                budget_min=user.budget_min,
                budget_max=user.budget_max,
                preferred_neighborhoods=user.preferred_neighborhoods or [],
                risk_tolerance=user.risk_tolerance,
                investment_type=user.investment_type,
                saved_listings=user.saved_listings or [],
                saved_conversations=user.saved_conversations or [],
                
            )
        )
        response_elapsed = time.time() - response_start
        total_elapsed = time.time() - start_time
        print(f"[LOGIN] Response building took {response_elapsed:.3f}s")
        print(f"[LOGIN] ✅ Login completed successfully in {total_elapsed:.3f}s total")
        return response
    except HTTPException:
        total_elapsed = time.time() - start_time
        print(f"[LOGIN] HTTPException raised after {total_elapsed:.3f}s")
        raise
    except Exception as e:
        total_elapsed = time.time() - start_time
        import traceback
        error_details = traceback.format_exc()
        print(f"[LOGIN] ❌ Error during login after {total_elapsed:.3f}s: {e}")
        print(error_details)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        subscription_tier=current_user.subscription_tier,
        queries_used=current_user.queries_used,
        queries_limit=current_user.queries_limit,
        budget_min=current_user.budget_min,
        budget_max=current_user.budget_max,
        preferred_neighborhoods=current_user.preferred_neighborhoods or [],
        risk_tolerance=current_user.risk_tolerance,
        investment_type=current_user.investment_type,
        saved_listings=current_user.saved_listings or [],
        saved_conversations=current_user.saved_conversations or [],
       
    )


@router.put("/me", response_model=UserResponse)
async def update_user_info(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user information."""
    if user_update.name is not None:
        current_user.name = user_update.name
    if user_update.budget_min is not None:
        current_user.budget_min = user_update.budget_min
    if user_update.budget_max is not None:
        current_user.budget_max = user_update.budget_max
    if user_update.preferred_neighborhoods is not None:
        current_user.preferred_neighborhoods = user_update.preferred_neighborhoods
    if user_update.risk_tolerance is not None:
        current_user.risk_tolerance = user_update.risk_tolerance
    if user_update.investment_type is not None:
        current_user.investment_type = user_update.investment_type

    
    db.commit()
    db.refresh(current_user)
    
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        subscription_tier=current_user.subscription_tier,
        queries_used=current_user.queries_used,
        queries_limit=current_user.queries_limit,
        budget_min=current_user.budget_min,
        budget_max=current_user.budget_max,
        preferred_neighborhoods=current_user.preferred_neighborhoods or [],
        risk_tolerance=current_user.risk_tolerance,
        investment_type=current_user.investment_type,
        saved_listings=current_user.saved_listings or [],
        saved_conversations=current_user.saved_conversations or [],
        
    )


@router.post("/subscribe")
async def subscribe_to_pro(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upgrade user to Pro subscription."""
    user = update_user_subscription(db, current_user.id, "pro")
    return {"message": "Successfully upgraded to Pro", "subscription_tier": user.subscription_tier}


@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change user password."""
    # Verify current password
    if not verify_password(password_data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect"
        )
    
    # Update password
    from app.utils.auth_utils import get_password_hash
    current_user.hashed_password = get_password_hash(password_data.new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}


@router.post("/cancel-subscription")
async def cancel_subscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel user subscription (downgrade from pro to free)."""
    if current_user.subscription_tier != "pro":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You don't have an active subscription to cancel"
        )
    
    user = update_user_subscription(db, current_user.id, "free")
    return {"message": "Subscription cancelled successfully", "subscription_tier": user.subscription_tier}


@router.post("/reset-password")
async def reset_password(email: EmailStr, db: Session = Depends(get_db)):
    """Request password reset (placeholder - implement email sending)."""
    user = get_user_by_email(db, email)
    if not user:
        # Don't reveal if email exists
        return {"message": "If the email exists, a password reset link has been sent"}
    # TODO: Send password reset email
    return {"message": "If the email exists, a password reset link has been sent"}

