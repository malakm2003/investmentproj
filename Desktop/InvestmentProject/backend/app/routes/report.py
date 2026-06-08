"""
Report generation endpoints.
"""
import sys
from pathlib import Path
from fastapi import APIRouter, HTTPException
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from financial_metrics import compute_property_metrics
from app.schemas.report_schema import ReportGenerateRequest, ReportGenerateResponse
from app.schemas.property_schema import Property
from app.utils.property_utils import (
    get_property_by_id, enrich_property_with_insights,
    get_comparable_properties, parse_price, parse_size, parse_rooms
)

router = APIRouter()


@router.post("/generate", response_model=ReportGenerateResponse)
async def generate_report(request: ReportGenerateRequest):
    """
    Generate a comprehensive investment report for a property.
    
    Includes:
    - Property details
    - Comparable properties (if requested)
    - Financial analysis (if requested)
    - Price prediction (if requested)
    """
    try:
        # Get property
        prop_dict = get_property_by_id(request.property_id)
        if not prop_dict:
            raise HTTPException(
                status_code=404,
                detail=f"Property with ID '{request.property_id}' not found"
            )
        
        # Enrich property
        enriched = enrich_property_with_insights(prop_dict)
        
        property_obj = Property(
            id=enriched.get('id'),
            table_name=enriched.get('table_name'),
            title=enriched.get('title'),
            price=enriched.get('price'),
            size=enriched.get('size'),
            location=enriched.get('location'),
            rooms=enriched.get('rooms'),
            beds=enriched.get('beds'),
            date=enriched.get('date'),
            latitude=float(enriched.get('latitude')) if enriched.get('latitude') is not None else None,
            longitude=float(enriched.get('longitude')) if enriched.get('longitude') is not None else None,
            scraped_at=str(enriched.get('scraped_at')) if enriched.get('scraped_at') is not None else None,
            predicted_price=enriched.get('predicted_price'),
            price_tag=enriched.get('price_tag'),
            price_discount_percent=enriched.get('price_discount_percent'),
            estimated_annual_rent=enriched.get('estimated_annual_rent'),
            estimated_cap_rate=enriched.get('estimated_cap_rate'),
            roi_estimate=enriched.get('roi_estimate'),
            price_per_sqm=enriched.get('price_per_sqm')
        )
        
        # Get comparables if requested
        comparables = None
        if request.include_comps:
            comps = get_comparable_properties(request.property_id, top_k=5)
            comparables = []
            for comp in comps:
                comparables.append(Property(
                    id=comp.get('id'),
                    table_name=comp.get('table_name'),
                    title=comp.get('title'),
                    price=comp.get('price'),
                    size=comp.get('size'),
                    location=comp.get('location'),
                    rooms=comp.get('rooms'),
                    beds=comp.get('beds'),
                    date=comp.get('date'),
                    latitude=float(comp.get('latitude')) if comp.get('latitude') is not None else None,
                    longitude=float(comp.get('longitude')) if comp.get('longitude') is not None else None,
                    scraped_at=str(comp.get('scraped_at')) if comp.get('scraped_at') is not None else None,
                    predicted_price=comp.get('predicted_price'),
                    price_tag=comp.get('price_tag'),
                    price_discount_percent=comp.get('price_discount_percent'),
                    estimated_annual_rent=comp.get('estimated_annual_rent'),
                    estimated_cap_rate=comp.get('estimated_cap_rate'),
                    roi_estimate=comp.get('roi_estimate'),
                    price_per_sqm=comp.get('price_per_sqm')
                ))
        
        # Generate financial analysis if requested
        financial_analysis = None
        if request.include_financial_analysis:
            current_price = parse_price(enriched.get('price'))
            if current_price:
                size = parse_size(enriched.get('size'))
                rooms = parse_rooms(enriched.get('rooms'))
                location = str(enriched.get('location', ''))
                
                metrics = compute_property_metrics(
                    purchase_price=current_price,
                    predicted_price=enriched.get('predicted_price'),
                    location=location,
                    size_sqm=size,
                    rooms=int(rooms) if rooms else None,
                    rental_yield_percent=5.0,
                    expenses_annual=None,
                    appreciation_rate=3.0
                )
                
                financial_analysis = {
                    "purchase_price": current_price,
                    "predicted_price": metrics.get('predicted_price'),
                    "price_discount_percent": metrics.get('price_discount_percent'),
                    "estimated_annual_rent": metrics.get('estimated_annual_rent'),
                    "estimated_expenses_annual": metrics.get('estimated_expenses_annual'),
                    "net_income_annual": metrics.get('net_income_annual'),
                    "cap_rate": metrics.get('cap_rate'),
                    "roi": metrics.get('roi'),
                    "total_return_5yr": metrics.get('total_return_5yr'),
                    "appreciation_rate": metrics.get('appreciation_rate'),
                    "monthly_rent": metrics.get('estimated_annual_rent') / 12 if metrics.get('estimated_annual_rent') else None,
                    "monthly_net_income": metrics.get('net_income_annual') / 12 if metrics.get('net_income_annual') else None,
                    "price_per_sqm": enriched.get('price_per_sqm')
                }
        
        return ReportGenerateResponse(
            property=property_obj,
            comparables=comparables,
            financial_analysis=financial_analysis,
            generated_at=datetime.now().isoformat()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in /report/generate endpoint: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")





