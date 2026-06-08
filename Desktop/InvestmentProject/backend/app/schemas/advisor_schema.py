"""
Schemas for advisor/recommendation endpoints.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class UserProfile(BaseModel):
    """User profile and investment goals."""
    query: str = Field(..., description="Natural language description of investment goals and requirements")
    budget_min: Optional[float] = Field(None, description="Minimum budget in EGP")
    budget_max: Optional[float] = Field(None, description="Maximum budget in EGP")
    neighborhoods: Optional[List[str]] = Field(None, description="Preferred neighborhoods/locations")
    investment_type: Optional[str] = Field(None, description="Type of investment: 'rental', 'flip', 'long_term', or 'any'")
    rooms_min: Optional[int] = Field(None, description="Minimum number of rooms")
    rooms_max: Optional[int] = Field(None, description="Maximum number of rooms")
    size_min: Optional[float] = Field(None, description="Minimum size in square meters")
    size_max: Optional[float] = Field(None, description="Maximum size in square meters")
    chat_id: Optional[int] = Field(None, description="Optional chat ID to save messages to")


class PropertyRecommendation(BaseModel):
    """Individual property recommendation."""
    property_id: Optional[str] = Field(None, description="Property identifier")
    title: str = Field(..., description="Property title/description")
    location: str = Field(..., description="Property location")
    price: str = Field(..., description="Current listing price")
    predicted_price: Optional[float] = Field(None, description="ML-predicted market price")
    price_tag: Optional[str] = Field(None, description="Price assessment: 'Underpriced', 'Overpriced', or 'Fair'")
    price_discount_percent: Optional[float] = Field(None, description="Percentage discount from predicted price")
    estimated_annual_rent: Optional[float] = Field(None, description="Estimated annual rental income")
    estimated_cap_rate: Optional[float] = Field(None, description="Estimated capitalization rate (%)")
    roi_estimate: Optional[float] = Field(None, description="Estimated ROI (%)")
    price_per_sqm: Optional[float] = Field(None, description="Price per square meter")
    rooms: Optional[str] = Field(None, description="Number of rooms")
    size: Optional[str] = Field(None, description="Property size")
    explanation: Optional[str] = Field(None, description="Why this property is recommended")
    strengths: Optional[List[str]] = Field(None, description="Key strengths of this property")
    risks: Optional[List[str]] = Field(None, description="Potential risks or concerns")
    investment_strategy: Optional[str] = Field(None, description="Recommended investment strategy")
    estimated_returns: Optional[str] = Field(None, description="Estimated returns and timeline")


class ActionStep(BaseModel):
    """Actionable next step."""
    step: str = Field(..., description="Action to take")
    description: Optional[str] = Field(None, description="Detailed description of the action")
    priority: Optional[str] = Field(None, description="Priority level: 'high', 'medium', or 'low'")


class AdvisorResponse(BaseModel):
    """Structured response from the advisor."""
    success: bool = Field(..., description="Whether the request was successful")
    message: str = Field(..., description="Overall message or summary")
    recommendations: List[PropertyRecommendation] = Field(..., description="Ranked property recommendations")
    action_steps: Optional[List[ActionStep]] = Field(None, description="Actionable next steps")
    risk_assessment: Optional[str] = Field(None, description="Overall risk assessment")
    raw_analysis: Optional[str] = Field(None, description="Raw LLM analysis text")
    properties_analyzed: int = Field(..., description="Number of properties analyzed")
    requirements_parsed: Dict[str, Any] = Field(..., description="Parsed user requirements")

