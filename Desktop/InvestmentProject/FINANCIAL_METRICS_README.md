# Financial Metrics Module

Helper functions for calculating ROI, cap rates, and other real estate investment metrics.

## Functions

### `compute_roi(purchase_price, expected_rent_annual, expenses_annual, appreciation_rate, holding_period_years)`

Calculate ROI and cap rate for a property.

**Parameters:**
- `purchase_price`: Property purchase price in EGP
- `expected_rent_annual`: Expected annual rental income in EGP
- `expenses_annual`: Annual expenses (maintenance, taxes, insurance, etc.) in EGP
- `appreciation_rate`: Expected annual appreciation rate (default: 0.0)
- `holding_period_years`: Number of years to hold (default: 1)

**Returns:**
```python
{
    "cap_rate": 4.0,           # Capitalization rate (%)
    "net_income": 200000,      # Annual net income (EGP)
    "roi": 4.0,                # Return on investment (%)
    "total_return": 20.0,       # Total return including appreciation (%)
    "cash_on_cash": 4.0        # Cash-on-cash return (%)
}
```

**Example:**
```python
from financial_metrics import compute_roi

metrics = compute_roi(
    purchase_price=5_000_000,
    expected_rent_annual=250_000,
    expenses_annual=50_000,
    appreciation_rate=3.0,
    holding_period_years=5
)
print(f"Cap Rate: {metrics['cap_rate']:.2f}%")
print(f"ROI: {metrics['roi']:.2f}%")
```

---

### `compute_cash_on_cash_return(purchase_price, down_payment, expected_rent_annual, expenses_annual, mortgage_payment_annual)`

Calculate cash-on-cash return (useful when using financing).

**Parameters:**
- `purchase_price`: Property purchase price in EGP
- `down_payment`: Down payment amount in EGP
- `expected_rent_annual`: Expected annual rental income in EGP
- `expenses_annual`: Annual expenses in EGP
- `mortgage_payment_annual`: Annual mortgage payment (optional)

**Returns:**
```python
{
    "cash_on_cash": 8.5,           # Cash-on-cash return (%)
    "annual_cash_flow": 170_000,   # Annual cash flow (EGP)
    "monthly_cash_flow": 14_167    # Monthly cash flow (EGP)
}
```

---

### `estimate_rental_income(purchase_price, location, size_sqm, rooms, rental_yield_percent)`

Estimate annual rental income based on property characteristics.

**Parameters:**
- `purchase_price`: Property purchase price in EGP
- `location`: Property location (for location-based adjustments)
- `size_sqm`: Property size in square meters
- `rooms`: Number of rooms
- `rental_yield_percent`: Expected rental yield (default: 5.0%)

**Returns:** Estimated annual rental income in EGP

**Location Multipliers:**
- Zamalek: 1.2x
- Maadi: 1.15x
- Heliopolis: 1.1x
- New Cairo: 1.05x
- Nasr City: 1.0x
- 6th October: 0.95x
- Mokattam: 0.9x

---

### `estimate_expenses(purchase_price, size_sqm, annual_maintenance_rate, annual_tax_rate, annual_insurance_rate)`

Estimate annual expenses for a property.

**Parameters:**
- `purchase_price`: Property purchase price in EGP
- `size_sqm`: Property size in square meters (optional)
- `annual_maintenance_rate`: Maintenance as % of price (default: 1.0%)
- `annual_tax_rate`: Property tax as % of price (default: 0.5%)
- `annual_insurance_rate`: Insurance as % of price (default: 0.3%)

**Returns:** Estimated total annual expenses in EGP

**Includes:**
- Maintenance
- Property taxes
- Insurance
- Property management fees (1% of purchase price)

---

### `compute_property_metrics(purchase_price, predicted_price, location, size_sqm, rooms, rental_yield_percent, expenses_annual, appreciation_rate)`

Compute comprehensive property investment metrics (all-in-one function).

**Parameters:**
- `purchase_price`: Property purchase price in EGP
- `predicted_price`: ML-predicted market price (optional)
- `location`: Property location
- `size_sqm`: Property size in square meters
- `rooms`: Number of rooms
- `rental_yield_percent`: Expected rental yield (default: 5.0%)
- `expenses_annual`: Annual expenses (if None, will be estimated)
- `appreciation_rate`: Expected annual appreciation (default: 3.0%)

**Returns:**
```python
{
    "purchase_price": 5000000,
    "predicted_price": 6000000,
    "price_discount_percent": 16.67,
    "estimated_annual_rent": 262500,
    "estimated_expenses_annual": 90000,
    "cap_rate": 3.45,
    "net_income_annual": 172500,
    "roi": 3.45,
    "total_return_5yr": 18.45,
    "appreciation_rate": 3.0
}
```

**Example:**
```python
from financial_metrics import compute_property_metrics

metrics = compute_property_metrics(
    purchase_price=5_000_000,
    predicted_price=6_000_000,
    location="New Cairo",
    size_sqm=150,
    rooms=3
)

print(f"Cap Rate: {metrics['cap_rate']:.2f}%")
print(f"ROI: {metrics['roi']:.2f}%")
print(f"Price Discount: {metrics['price_discount_percent']:.2f}%")
```

---

### `compute_break_even_rent(purchase_price, expenses_annual, down_payment, mortgage_payment_annual, target_cash_on_cash)`

Calculate minimum rental income needed to break even or achieve target return.

**Parameters:**
- `purchase_price`: Property purchase price in EGP
- `expenses_annual`: Annual expenses in EGP
- `down_payment`: Down payment amount (if financed, optional)
- `mortgage_payment_annual`: Annual mortgage payment (if financed, optional)
- `target_cash_on_cash`: Target cash-on-cash return % (default: 0% = break even)

**Returns:** Minimum required annual rental income in EGP

---

## Integration with Agent Tools

The `compute_numeric_insights()` function in `agent_tools.py` now automatically uses these financial metrics functions to provide comprehensive investment analysis for each property listing.

## Usage in Agent Pipeline

The financial metrics are automatically calculated when you run:
```python
from agent_pipeline import run_investment_advisor

result = run_investment_advisor("3 bedroom apartment in New Cairo under 5 million")
```

The agent will include:
- Cap rates
- ROI estimates
- Estimated rental income
- Net income calculations
- Price discount percentages (if underpriced)

