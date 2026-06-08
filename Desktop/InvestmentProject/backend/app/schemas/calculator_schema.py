"""
Schemas for calculator endpoints.
"""
from pydantic import BaseModel, Field
from typing import Optional


class YieldCalculatorRequest(BaseModel):
    """Request for yield calculation."""
    purchase_price: float = Field(..., description="Purchase price in EGP")
    annual_rent: Optional[float] = Field(None, description="Annual rental income in EGP (optional)")
    expenses_annual: Optional[float] = Field(None, description="Annual expenses in EGP (optional)")
    location: Optional[str] = Field(None, description="Property location for rent estimation")
    size_sqm: Optional[float] = Field(None, description="Property size in sqm for rent estimation")
    rooms: Optional[int] = Field(None, description="Number of rooms for rent estimation")
    rental_yield_percent: Optional[float] = Field(5.0, description="Expected rental yield percentage (default: 5%)")
    appreciation_rate: Optional[float] = Field(3.0, description="Expected annual appreciation rate (default: 3%)")
    holding_period_years: Optional[int] = Field(1, description="Holding period in years (default: 1)")


class YieldCalculatorResponse(BaseModel):
    """Response for yield calculation."""
    purchase_price: float
    estimated_annual_rent: Optional[float] = None
    estimated_expenses_annual: Optional[float] = None
    net_income_annual: Optional[float] = None
    cap_rate: Optional[float] = None
    roi: Optional[float] = None
    total_return: Optional[float] = None
    monthly_rent: Optional[float] = None
    monthly_net_income: Optional[float] = None





