"""
Schemas for user-related endpoints.
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict


class UserSignup(BaseModel):
    """Schema for user signup."""
    email: EmailStr
    name: str
    password: str


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    email: str
    name: str
    subscription_tier: str
    queries_used: int
    queries_limit: int
    budget_min: Optional[int] = None
    budget_max: Optional[int] = None
    preferred_neighborhoods: List[str] = []
    risk_tolerance: str = "medium"
    investment_type: str = "any"
    saved_listings: List[Dict] = []
    saved_conversations: List[Dict] = []

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """Schema for updating user information."""
    name: Optional[str] = None
    budget_min: Optional[int] = None
    budget_max: Optional[int] = None
    preferred_neighborhoods: Optional[List[str]] = None
    risk_tolerance: Optional[str] = None
    investment_type: Optional[str] = None


class PasswordChange(BaseModel):
    """Schema for password change."""
    current_password: str
    new_password: str


class TokenResponse(BaseModel):
    """Schema for token response."""
    access_token: str
    token_type: str
    user: UserResponse

