"""
Calculator endpoints.
"""
import sys
from pathlib import Path
from fastapi import APIRouter, HTTPException

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from financial_metrics import (
    compute_roi,
    estimate_rental_income,
    estimate_expenses
)
from app.schemas.calculator_schema import YieldCalculatorRequest, YieldCalculatorResponse

router = APIRouter()


@router.post("/yield", response_model=YieldCalculatorResponse)
async def calculate_yield(request: YieldCalculatorRequest):
    """
    Calculate yield, ROI, and other financial metrics for a property investment.
    """
    try:
        # Estimate rent if not provided
        if request.annual_rent is None:
            estimated_rent = estimate_rental_income(
                purchase_price=request.purchase_price,
                location=request.location or "",
                size_sqm=request.size_sqm,
                rooms=request.rooms,
                rental_yield_percent=request.rental_yield_percent or 5.0
            )
        else:
            estimated_rent = request.annual_rent
        
        # Estimate expenses if not provided
        if request.expenses_annual is None:
            estimated_expenses = estimate_expenses(
                purchase_price=request.purchase_price,
                size_sqm=request.size_sqm
            )
        else:
            estimated_expenses = request.expenses_annual
        
        # Calculate ROI metrics
        roi_metrics = compute_roi(
            purchase_price=request.purchase_price,
            expected_rent_annual=estimated_rent,
            expenses_annual=estimated_expenses,
            appreciation_rate=request.appreciation_rate or 3.0,
            holding_period_years=request.holding_period_years or 1
        )
        
        net_income = estimated_rent - estimated_expenses
        
        return YieldCalculatorResponse(
            purchase_price=request.purchase_price,
            estimated_annual_rent=estimated_rent,
            estimated_expenses_annual=estimated_expenses,
            net_income_annual=net_income,
            cap_rate=roi_metrics.get('cap_rate'),
            roi=roi_metrics.get('roi'),
            total_return=roi_metrics.get('total_return'),
            monthly_rent=estimated_rent / 12 if estimated_rent else None,
            monthly_net_income=net_income / 12 if net_income else None
        )
    
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in /calculator/yield endpoint: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error calculating yield: {str(e)}")





