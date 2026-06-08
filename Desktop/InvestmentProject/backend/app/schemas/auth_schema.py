"""
Schemas for authentication endpoints.
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict


class UserSignup(BaseModel):
    email: EmailStr
    name: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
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


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class UserUpdate(BaseModel):
    name: Optional[str] = None
    budget_min: Optional[int] = None
    budget_max: Optional[int] = None
    preferred_neighborhoods: Optional[List[str]] = None
    risk_tolerance: Optional[str] = None
    investment_type: Optional[str] = None

