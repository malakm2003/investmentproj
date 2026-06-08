"""
Quick test script for the investment advisor agent.
"""

from agent_pipeline import run_investment_advisor

# Test queries
test_queries = [
    "I'm looking for a 3 bedroom apartment in New Cairo under 5 million EGP for rental income",
    "Find me properties under 10 million EGP in Zamalek or Maadi",
    "I want to flip a property, budget up to 8 million, 2-4 bedrooms"
]

if __name__ == "__main__":
    print("Testing Investment Advisor Agent\n")
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*60}")
        print(f"TEST {i}: {query}")
        print('='*60)
        
        try:
            result = run_investment_advisor(query)
            print("\n" + "="*60)
            print("RESULT:")
            print("="*60)
            print(result[:500] + "..." if len(result) > 500 else result)
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
        
        print("\n")

