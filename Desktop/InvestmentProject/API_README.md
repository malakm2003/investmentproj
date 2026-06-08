# Investment Advisor API

REST API for getting personalized real estate investment recommendations using the retrieval → numeric → LLM chain.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure your `.env` file has the required environment variables:
- `OPENAI_API_KEY`
- `PINECONE_API_KEY` (optional, falls back to SQL)
- `DB_URL` (PostgreSQL connection string)

## Running the API

Start the FastAPI server:

```bash
uvicorn api:app --reload
```

Or using Python directly:

```bash
python api.py
```

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## API Endpoints

### POST /advisor

Get personalized investment recommendations.

**Request Body:**
```json
{
  "query": "I'm looking for a 3 bedroom apartment in New Cairo under 5 million EGP for rental income",
  "budget_min": 2000000,  // Optional
  "budget_max": 5000000,  // Optional
  "neighborhoods": ["New Cairo", "Zamalek"],  // Optional
  "investment_type": "rental",  // Optional: "rental", "flip", "long_term", or "any"
  "rooms_min": 2,  // Optional
  "rooms_max": 4,  // Optional
  "size_min": 100,  // Optional (square meters)
  "size_max": 200   // Optional (square meters)
}
```

**Response:**
```json
{
  "success": true,
  "message": "Found 15 properties matching your criteria...",
  "recommendations": [
    {
      "property_id": "prop_1",
      "title": "3BR Apartment in New Cairo",
      "location": "New Cairo, Cairo",
      "price": "4,500,000 EGP",
      "predicted_price": 4800000.0,
      "price_tag": "Underpriced",
      "price_discount_percent": 6.25,
      "estimated_annual_rent": 225000.0,
      "estimated_cap_rate": 5.0,
      "roi_estimate": 5.5,
      "price_per_sqm": 15000.0,
      "rooms": "3",
      "size": "300 sqm",
      "explanation": "Ranked #1 based on investment potential...",
      "strengths": ["Underpriced", "Good location"],
      "risks": ["Market volatility"],
      "investment_strategy": "Rental income",
      "estimated_returns": "5-7% annual ROI"
    }
  ],
  "action_steps": [
    {
      "step": "Schedule property inspection",
      "description": "Visit the top 3 properties...",
      "priority": "high"
    }
  ],
  "risk_assessment": "Overall market risk is moderate...",
  "raw_analysis": "Full LLM analysis text...",
  "properties_analyzed": 15,
  "requirements_parsed": {
    "budget_min": 2000000,
    "budget_max": 5000000,
    "neighborhoods": ["New Cairo"],
    "investment_type": "rental",
    "rooms_min": 3,
    "rooms_max": 3
  }
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "investment-advisor-api"
}
```

### GET /

Root endpoint with API information.

## Example Usage

### Using curl:

```bash
curl -X POST "http://localhost:8000/advisor" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "I want a 2 bedroom apartment in Zamalek for rental income, budget up to 3 million EGP"
  }'
```

### Using Python requests:

```python
import requests

response = requests.post(
    "http://localhost:8000/advisor",
    json={
        "query": "Looking for investment properties in New Cairo",
        "budget_max": 5000000,
        "investment_type": "rental"
    }
)

result = response.json()
print(f"Found {result['properties_analyzed']} properties")
for rec in result['recommendations']:
    print(f"- {rec['title']}: {rec['price']} (ROI: {rec['roi_estimate']}%)")
```

### Using the test script:

```bash
# Make sure the API is running first
python test_api.py
```

## How It Works

The `/advisor` endpoint follows this pipeline:

1. **Parse Requirements**: Extracts budget, location, investment type, etc. from the query
2. **Retrieve Comparables**: Uses vector search (Pinecone) + SQL filters to find matching properties
3. **Compute Numeric Insights**: 
   - ML price predictions
   - ROI calculations
   - Cap rate estimates
   - Price tags (Underpriced/Overpriced/Fair)
4. **Generate LLM Recommendations**: Uses GPT-4 to synthesize recommendations with explanations
5. **Structure Response**: Parses LLM output and combines with property data into structured JSON

## CORS

The API includes CORS middleware configured to allow all origins. In production, you should restrict this to your frontend domain:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],
    ...
)
```

## Next Steps

- Add authentication/authorization
- Add rate limiting
- Add request logging
- Add caching for common queries
- Add WebSocket support for streaming responses
- Add batch processing for multiple queries

