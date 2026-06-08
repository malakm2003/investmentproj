"""
Pydantic schemas for chat-related requests and responses.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ChatMessageCreate(BaseModel):
    """Schema for creating a new chat message."""
    content: str
    role: str  # "user" or "bot"
    metadata: Optional[str] = None  # JSON string for storing recommendations, etc.


class ChatMessageResponse(BaseModel):
    """Schema for chat message response."""
    id: int
    chat_id: int
    role: str
    content: str
    created_at: datetime
    metadata: Optional[str] = None

    class Config:
        from_attributes = True


class ChatCreate(BaseModel):
    """Schema for creating a new chat."""
    title: Optional[str] = None


class ChatResponse(BaseModel):
    """Schema for chat response."""
    id: int
    user_id: int
    title: Optional[str]
    created_at: datetime
    updated_at: datetime
    message_count: Optional[int] = 0  # Number of messages in the chat

    class Config:
        from_attributes = True


class ChatWithMessagesResponse(BaseModel):
    """Schema for chat with its messages."""
    id: int
    user_id: int
    title: Optional[str]
    created_at: datetime
    updated_at: datetime
    messages: List[ChatMessageResponse]

    class Config:
        from_attributes = True





