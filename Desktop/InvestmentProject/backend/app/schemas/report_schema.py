"""
Schemas for report generation endpoints.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from app.schemas.property_schema import Property


class ReportGenerateRequest(BaseModel):
    """Request for report generation."""
    property_id: str = Field(..., description="Property ID (format: table_name:id)")
    include_comps: Optional[bool] = Field(True, description="Include comparable properties")
    include_financial_analysis: Optional[bool] = Field(True, description="Include financial analysis")
    include_prediction: Optional[bool] = Field(True, description="Include price prediction")


class ReportGenerateResponse(BaseModel):
    """Response for report generation."""
    property: Property
    comparables: Optional[List[Property]] = None
    financial_analysis: Optional[Dict[str, Any]] = None
    generated_at: str





