"""
Pydantic schemas for request/response models.
"""
from app.schemas.advisor_schema import UserProfile, PropertyRecommendation, ActionStep, AdvisorResponse
from app.schemas.auth_schema import UserSignup, UserLogin, UserResponse, TokenResponse, UserUpdate
from app.schemas.property_schema import Property, PropertyListResponse
from app.schemas.calculator_schema import YieldCalculatorRequest, YieldCalculatorResponse
from app.schemas.report_schema import ReportGenerateRequest, ReportGenerateResponse
from app.schemas.chat_schema import ChatCreate, ChatResponse, ChatMessageCreate, ChatMessageResponse, ChatWithMessagesResponse

__all__ = [
    "UserProfile",
    "PropertyRecommendation",
    "ActionStep",
    "AdvisorResponse",
    "UserSignup",
    "UserLogin",
    "UserResponse",
    "TokenResponse",
    "UserUpdate",
    "Property",
    "PropertyListResponse",
    "YieldCalculatorRequest",
    "YieldCalculatorResponse",
    "ReportGenerateRequest",
    "ReportGenerateResponse",
    "ChatCreate",
    "ChatResponse",
    "ChatMessageCreate",
    "ChatMessageResponse",
    "ChatWithMessagesResponse",
]

