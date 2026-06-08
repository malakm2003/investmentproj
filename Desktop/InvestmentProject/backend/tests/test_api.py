"""
Simple test script for the Investment Advisor API.
Run this after starting the API server with: uvicorn api:app --reload
"""

import requests
import json

API_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint."""
    print("Testing health check...")
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_advisor():
    """Test the /advisor endpoint."""
    print("Testing /advisor endpoint...")
    
    # Example 1: Simple query
    payload = {
        "query": "I'm looking for a 3 bedroom apartment in New Cairo under 5 million EGP for rental income"
    }
    
    print(f"Request: {json.dumps(payload, indent=2)}")
    print("\nSending request...")
    
    response = requests.post(f"{API_URL}/advisor", json=payload)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Success!")
        print(f"Properties analyzed: {result['properties_analyzed']}")
        print(f"Recommendations: {len(result['recommendations'])}")
        print(f"\nTop Recommendations:")
        for i, rec in enumerate(result['recommendations'][:3], 1):
            print(f"\n{i}. {rec['title']}")
            print(f"   Location: {rec['location']}")
            print(f"   Price: {rec['price']}")
            if rec.get('predicted_price'):
                print(f"   Predicted Price: {rec['predicted_price']:,.0f} EGP")
            if rec.get('price_tag'):
                print(f"   Tag: {rec['price_tag']}")
            if rec.get('roi_estimate'):
                print(f"   ROI: {rec['roi_estimate']:.1f}%")
            if rec.get('explanation'):
                print(f"   Explanation: {rec['explanation'][:200]}...")
    else:
        print(f"❌ Error: {response.text}")
    
    print("\n" + "="*60 + "\n")

def test_advisor_with_explicit_fields():
    """Test the /advisor endpoint with explicit fields."""
    print("Testing /advisor endpoint with explicit fields...")
    
    payload = {
        "query": "Looking for investment properties",
        "budget_min": 2000000,
        "budget_max": 5000000,
        "neighborhoods": ["New Cairo", "Zamalek"],
        "investment_type": "rental",
        "rooms_min": 2,
        "rooms_max": 4
    }
    
    print(f"Request: {json.dumps(payload, indent=2)}")
    print("\nSending request...")
    
    response = requests.post(f"{API_URL}/advisor", json=payload)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ Success!")
        print(f"Properties analyzed: {result['properties_analyzed']}")
        print(f"Requirements parsed: {json.dumps(result['requirements_parsed'], indent=2)}")
    else:
        print(f"❌ Error: {response.text}")
    
    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    print("="*60)
    print("Investment Advisor API Test")
    print("="*60)
    print()
    
    try:
        test_health()
        test_advisor()
        test_advisor_with_explicit_fields()
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to API server.")
        print("Make sure the server is running with: uvicorn api:app --reload")
    except Exception as e:
        print(f"❌ Error: {e}")

