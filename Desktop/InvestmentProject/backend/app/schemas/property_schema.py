"""
Schemas for property endpoints.
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class Property(BaseModel):
    """Property details."""
    id: Optional[int] = Field(None, description="Property ID")
    table_name: Optional[str] = Field(None, description="Source table (properties or aqarmap_properties)")
    title: Optional[str] = Field(None, description="Property title")
    price: Optional[str] = Field(None, description="Listing price")
    size: Optional[str] = Field(None, description="Property size")
    location: Optional[str] = Field(None, description="Property location")
    rooms: Optional[str] = Field(None, description="Number of rooms")
    beds: Optional[int] = Field(None, description="Number of bedrooms")
    date: Optional[str] = Field(None, description="Listing date")
    latitude: Optional[float] = Field(None, description="Latitude coordinate")
    longitude: Optional[float] = Field(None, description="Longitude coordinate")
    scraped_at: Optional[str] = Field(None, description="When property was scraped")
    predicted_price: Optional[float] = Field(None, description="ML-predicted market price")
    price_tag: Optional[str] = Field(None, description="Price assessment")
    price_discount_percent: Optional[float] = Field(None, description="Percentage discount from predicted price")
    estimated_annual_rent: Optional[float] = Field(None, description="Estimated annual rental income")
    estimated_cap_rate: Optional[float] = Field(None, description="Estimated capitalization rate (%)")
    roi_estimate: Optional[float] = Field(None, description="Estimated ROI (%)")
    price_per_sqm: Optional[float] = Field(None, description="Price per square meter")


class PropertyListResponse(BaseModel):
    """Response for property list."""
    properties: List[Property] = Field(..., description="List of properties")
    total: int = Field(..., description="Total number of properties")
    page: Optional[int] = Field(1, description="Current page number")
    page_size: Optional[int] = Field(50, description="Number of properties per page")

