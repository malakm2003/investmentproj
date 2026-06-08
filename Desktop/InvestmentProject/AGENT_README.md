# Real Estate Investment Advisor Agent

An LLM-powered agent that helps users find and analyze real estate investment opportunities using:
- **Vector Search** (Pinecone) for semantic property matching
- **ML Price Predictions** for identifying underpriced properties
- **ROI Calculations** for investment analysis
- **LangChain** for natural language recommendations

## Architecture

### Tools/Functions

1. **`get_user_requirements(user_input)`**
   - Parses natural language to extract:
     - Budget range (min/max)
     - Neighborhoods/locations
     - Investment type (rental, flip, long-term)
     - Room requirements
     - Size requirements

2. **`retrieve_comparables(requirements)`**
   - Uses Pinecone vector search for semantic matching
   - Falls back to SQL if vector search unavailable
   - Applies filters (budget, location, rooms, size)
   - Returns top matching properties

3. **`compute_numeric_insights(listings)`**
   - Calls ML model to predict property prices
   - Calculates price difference and tags (Underpriced/Overpriced/Fair)
   - Estimates ROI and cap rates
   - Computes price per sqm

4. **`synthesize_recommendation(context)`**
   - Formats listings with insights for LLM
   - Ranks by investment potential
   - Creates summary with key metrics

### LangChain Pipeline

The pipeline follows this flow:

```
User Input
    ↓
get_user_requirements() → Parse requirements
    ↓
retrieve_comparables() → Vector search + SQL filters
    ↓
compute_numeric_insights() → ML predictions + ROI
    ↓
synthesize_recommendation() → Format summary
    ↓
LLM Chain → Generate final recommendation
    ↓
Final Output
```

## Usage

### Basic Usage

```python
from agent_pipeline import run_investment_advisor

query = "I'm looking for a 3 bedroom apartment in New Cairo under 5 million EGP for rental income"
recommendation = run_investment_advisor(query)
print(recommendation)
```

### Interactive Mode

```python
from agent_pipeline import run_agent_interactive

run_agent_interactive()
```

### Command Line

```bash
python agent_pipeline.py
```

## Example Queries

- "Find me a 3 bedroom apartment in New Cairo under 5 million EGP for rental income"
- "I want properties in Zamalek or Maadi, budget up to 10 million"
- "Looking to flip a property, 2-4 bedrooms, under 8 million EGP"
- "Show me long-term investment properties in Heliopolis"

## Requirements

- OpenAI API key (for embeddings and LLM)
- Pinecone API key (for vector search)
- PostgreSQL database with property listings
- Trained ML model (`property_price_model.joblib`)

## Configuration

Set in `.env`:
```env
OPENAI_API_KEY=your_key
PINECONE_API_KEY=your_key
DB_URL=postgresql://user@localhost:5432/real_estate
```

## Output Format

The agent provides:
1. **Ranked Recommendations** (top 5 properties)
2. **Detailed Analysis** for each property:
   - Investment rationale
   - Strengths and risks
   - Investment strategy
   - Estimated returns
3. **Action Steps**:
   - Inspection priorities
   - Offer strategy
   - Negotiation points
   - Due diligence checklist

## Files

- `agent_tools.py` - Core tool functions
- `agent_pipeline.py` - LangChain pipeline and main interface
- `test_agent.py` - Test script
- `predict_helper.py` - ML model helper functions

## Testing

```bash
python test_agent.py
```

## Future Enhancements

- Add rental income data for accurate cap rate calculations
- Implement property comparison features
- Add market trend analysis
- Support for multiple investment strategies


