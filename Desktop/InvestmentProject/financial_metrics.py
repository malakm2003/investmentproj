"""
Financial metrics and ROI calculation helpers for real estate investment analysis.
"""

from typing import Dict, Optional


def compute_roi(
    purchase_price: float,
    expected_rent_annual: float,
    expenses_annual: float,
    appreciation_rate: float = 0.0,
    holding_period_years: int = 1
) -> Dict[str, float]:
    """
    Compute ROI (Return on Investment) and cap rate for a property.
    
    Args:
        purchase_price: Property purchase price in EGP
        expected_rent_annual: Expected annual rental income in EGP
        expenses_annual: Annual expenses (maintenance, taxes, insurance, etc.) in EGP
        appreciation_rate: Expected annual appreciation rate (default: 0.0 = 0%)
        holding_period_years: Number of years to hold the property (default: 1)
    
    Returns:
        Dictionary with:
        - cap_rate: Capitalization rate (annual return %)
        - net_income: Annual net income after expenses
        - roi: Return on investment percentage
        - total_return: Total return including appreciation
        - cash_on_cash: Cash-on-cash return (if down payment provided)
    """
    if purchase_price <= 0:
        return {
            "cap_rate": 0.0,
            "net_income": 0.0,
            "roi": 0.0,
            "total_return": 0.0,
            "cash_on_cash": 0.0
        }
    
    # Calculate net income
    net_income = expected_rent_annual - expenses_annual
    
    # Cap rate = Net Operating Income / Purchase Price
    cap_rate = (net_income / purchase_price) * 100 if purchase_price > 0 else 0.0
    
    # ROI = (Net Income / Purchase Price) * 100
    roi = (net_income / purchase_price) * 100 if purchase_price > 0 else 0.0
    
    # Total return including appreciation
    appreciation_value = purchase_price * (appreciation_rate / 100) * holding_period_years
    total_return = ((net_income * holding_period_years + appreciation_value) / purchase_price) * 100
    
    return {
        "cap_rate": cap_rate,
        "net_income": net_income,
        "roi": roi,
        "total_return": total_return,
        "cash_on_cash": roi  # Same as ROI if no down payment specified
    }


def compute_cash_on_cash_return(
    purchase_price: float,
    down_payment: float,
    expected_rent_annual: float,
    expenses_annual: float,
    mortgage_payment_annual: Optional[float] = None
) -> Dict[str, float]:
    """
    Compute cash-on-cash return (useful when using financing).
    
    Args:
        purchase_price: Property purchase price in EGP
        down_payment: Down payment amount in EGP
        expected_rent_annual: Expected annual rental income in EGP
        expenses_annual: Annual expenses in EGP
        mortgage_payment_annual: Annual mortgage payment (if financed)
    
    Returns:
        Dictionary with:
        - cash_on_cash: Cash-on-cash return percentage
        - annual_cash_flow: Annual cash flow after all expenses
        - monthly_cash_flow: Monthly cash flow
    """
    if down_payment <= 0:
        return {
            "cash_on_cash": 0.0,
            "annual_cash_flow": 0.0,
            "monthly_cash_flow": 0.0
        }
    
    # Calculate net operating income
    net_operating_income = expected_rent_annual - expenses_annual
    
    # Subtract mortgage payment if provided
    if mortgage_payment_annual:
        annual_cash_flow = net_operating_income - mortgage_payment_annual
    else:
        annual_cash_flow = net_operating_income
    
    # Cash-on-cash return = Annual Cash Flow / Down Payment
    cash_on_cash = (annual_cash_flow / down_payment) * 100 if down_payment > 0 else 0.0
    
    monthly_cash_flow = annual_cash_flow / 12
    
    return {
        "cash_on_cash": cash_on_cash,
        "annual_cash_flow": annual_cash_flow,
        "monthly_cash_flow": monthly_cash_flow
    }


def estimate_rental_income(
    purchase_price: float,
    location: str = "",
    size_sqm: Optional[float] = None,
    rooms: Optional[int] = None,
    rental_yield_percent: float = 5.0
) -> float:
    """
    Estimate annual rental income based on property characteristics.
    
    Args:
        purchase_price: Property purchase price in EGP
        location: Property location (for location-based adjustments)
        size_sqm: Property size in square meters
        rooms: Number of rooms
        rental_yield_percent: Expected rental yield percentage (default: 5%)
    
    Returns:
        Estimated annual rental income in EGP
    """
    # Base calculation: rental yield
    base_rent = purchase_price * (rental_yield_percent / 100)
    
    # Adjustments based on location (premium areas get higher yields)
    location_multipliers = {
        "zamalek": 1.2,
        "maadi": 1.15,
        "heliopolis": 1.1,
        "new cairo": 1.05,
        "nasr city": 1.0,
        "6th october": 0.95,
        "mokattam": 0.9
    }
    
    location_lower = location.lower()
    multiplier = 1.0
    for loc, mult in location_multipliers.items():
        if loc in location_lower:
            multiplier = mult
            break
    
    adjusted_rent = base_rent * multiplier
    
    # Adjustments based on size (larger properties may have lower per-sqm rent)
    if size_sqm:
        if size_sqm > 200:
            adjusted_rent *= 0.95  # Slightly lower for very large properties
        elif size_sqm < 80:
            adjusted_rent *= 1.1  # Higher for smaller, more affordable units
    
    return adjusted_rent


def estimate_expenses(
    purchase_price: float,
    size_sqm: Optional[float] = None,
    annual_maintenance_rate: float = 1.0,
    annual_tax_rate: float = 0.5,
    annual_insurance_rate: float = 0.3
) -> float:
    """
    Estimate annual expenses for a property.
    
    Args:
        purchase_price: Property purchase price in EGP
        size_sqm: Property size in square meters
        annual_maintenance_rate: Annual maintenance as % of purchase price (default: 1%)
        annual_tax_rate: Annual property tax as % of purchase price (default: 0.5%)
        annual_insurance_rate: Annual insurance as % of purchase price (default: 0.3%)
    
    Returns:
        Estimated total annual expenses in EGP
    """
    maintenance = purchase_price * (annual_maintenance_rate / 100)
    taxes = purchase_price * (annual_tax_rate / 100)
    insurance = purchase_price * (annual_insurance_rate / 100)
    
    # Property management fee (if applicable) - typically 5-10% of rent
    # We'll estimate this as 1% of purchase price
    management_fee = purchase_price * 0.01
    
    total_expenses = maintenance + taxes + insurance + management_fee
    
    return total_expenses


def compute_break_even_rent(
    purchase_price: float,
    expenses_annual: float,
    down_payment: Optional[float] = None,
    mortgage_payment_annual: Optional[float] = None,
    target_cash_on_cash: float = 0.0
) -> float:
    """
    Calculate the minimum rental income needed to break even or achieve target return.
    
    Args:
        purchase_price: Property purchase price in EGP
        expenses_annual: Annual expenses in EGP
        down_payment: Down payment amount (if financed)
        mortgage_payment_annual: Annual mortgage payment (if financed)
        target_cash_on_cash: Target cash-on-cash return percentage (default: 0% = break even)
    
    Returns:
        Minimum required annual rental income in EGP
    """
    # Base expenses
    required_income = expenses_annual
    
    # Add mortgage payment if financed
    if mortgage_payment_annual:
        required_income += mortgage_payment_annual
    
    # Add target return if specified
    if target_cash_on_cash > 0 and down_payment:
        target_return = down_payment * (target_cash_on_cash / 100)
        required_income += target_return
    
    return required_income


def compute_property_metrics(
    purchase_price: float,
    predicted_price: Optional[float] = None,
    location: str = "",
    size_sqm: Optional[float] = None,
    rooms: Optional[int] = None,
    rental_yield_percent: float = 5.0,
    expenses_annual: Optional[float] = None,
    appreciation_rate: float = 3.0
) -> Dict[str, float]:
    """
    Compute comprehensive property investment metrics.
    
    Args:
        purchase_price: Property purchase price in EGP
        predicted_price: ML-predicted market price (optional)
        location: Property location
        size_sqm: Property size in square meters
        rooms: Number of rooms
        rental_yield_percent: Expected rental yield percentage
        expenses_annual: Annual expenses (if None, will be estimated)
        appreciation_rate: Expected annual appreciation rate
    
    Returns:
        Dictionary with all computed metrics
    """
    # Estimate rental income
    estimated_rent = estimate_rental_income(
        purchase_price, location, size_sqm, rooms, rental_yield_percent
    )
    
    # Estimate expenses if not provided
    if expenses_annual is None:
        expenses_annual = estimate_expenses(purchase_price, size_sqm)
    
    # Compute ROI and cap rate
    roi_metrics = compute_roi(
        purchase_price, estimated_rent, expenses_annual, appreciation_rate
    )
    
    # Calculate price difference if predicted price available
    price_discount = None
    if predicted_price:
        price_discount = ((predicted_price - purchase_price) / predicted_price) * 100
    
    # Compile all metrics
    metrics = {
        "purchase_price": purchase_price,
        "predicted_price": predicted_price,
        "price_discount_percent": price_discount,
        "estimated_annual_rent": estimated_rent,
        "estimated_expenses_annual": expenses_annual,
        "cap_rate": roi_metrics["cap_rate"],
        "net_income_annual": roi_metrics["net_income"],
        "roi": roi_metrics["roi"],
        "total_return_5yr": roi_metrics["total_return"],
        "appreciation_rate": appreciation_rate
    }
    
    return metrics

