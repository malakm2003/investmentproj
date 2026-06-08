"""
Tools/functions for the LLM agent to analyze real estate investments.
"""

import re
import pandas as pd
from typing import Dict, List, Optional, Any
from sqlalchemy import create_engine
from pinecone import Pinecone
from openai import OpenAI
from dotenv import load_dotenv
import os
from predict_helper import load_model, predict_price, tag_listing
from financial_metrics import (
    compute_property_metrics,
    estimate_rental_income,
    estimate_expenses,
    compute_roi
)
import warnings
warnings.filterwarnings('ignore')  # Suppress sklearn warnings

load_dotenv()

# Initialize clients
DB_URL = os.getenv("DB_URL", "postgresql://malak.abdelhamid@localhost:5432/real_estate")
engine = create_engine(DB_URL)

# Initialize Pinecone
pinecone_key = os.getenv("PINECONE_API_KEY")
if pinecone_key:
    pc = Pinecone(api_key=pinecone_key)
    pinecone_index = pc.Index("property-listings")
else:
    pinecone_index = None

# Initialize OpenAI for embeddings
openai_key = os.getenv("OPENAI_API_KEY")
openai_client = OpenAI(api_key=openai_key) if openai_key else None

# Load ML model
try:
    price_model = load_model()
except Exception as e:
    price_model = None
    print(f"⚠️  Price prediction model not available: {e}")


def get_user_requirements(user_input: str) -> Dict[str, Any]:
    """
    Parse user input to extract budget, neighborhoods, and investment type.
    
    Args:
        user_input: User's natural language query
    
    Returns:
        Dictionary with parsed requirements:
        {
            'budget_min': float or None,
            'budget_max': float or None,
            'neighborhoods': List[str],
            'investment_type': str,  # 'rental', 'flip', 'long_term', 'any'
            'rooms_min': int or None,
            'rooms_max': int or None,
            'size_min': float or None,
            'size_max': float or None
        }
    """
    requirements = {
        'budget_min': None,
        'budget_max': None,
        'neighborhoods': [],
        'investment_type': 'any',
        'rooms_min': None,
        'rooms_max': None,
        'size_min': None,
        'size_max': None
    }
    
    user_lower = user_input.lower()
    
    # Extract budget
    # Look for patterns like "under 5 million", "between 2 and 4 million", "up to 10M"
    budget_patterns = [
        r'under\s+([\d.]+)\s*(?:million|m|egp)',
        r'up\s+to\s+([\d.]+)\s*(?:million|m|egp)',
        r'max(?:imum)?\s+([\d.]+)\s*(?:million|m|egp)',
        r'less\s+than\s+([\d.]+)\s*(?:million|m|egp)',
        r'between\s+([\d.]+)\s*(?:and|to)\s+([\d.]+)\s*(?:million|m|egp)',
        r'([\d.]+)\s*(?:to|-)\s+([\d.]+)\s*(?:million|m|egp)',
        r'over\s+([\d.]+)\s*(?:million|m|egp)',
        r'at\s+least\s+([\d.]+)\s*(?:million|m|egp)',
        r'min(?:imum)?\s+([\d.]+)\s*(?:million|m|egp)',
    ]
    
    for pattern in budget_patterns:
        match = re.search(pattern, user_lower)
        if match:
            groups = match.groups()
            if len(groups) == 1:
                # Single value (max or min)
                value = float(groups[0]) * 1000000  # Convert million to EGP
                if 'under' in pattern or 'up to' in pattern or 'max' in pattern or 'less than' in pattern:
                    requirements['budget_max'] = value
                else:
                    requirements['budget_min'] = value
            elif len(groups) == 2:
                # Range
                requirements['budget_min'] = float(groups[0]) * 1000000
                requirements['budget_max'] = float(groups[1]) * 1000000
    
    # Extract neighborhoods/locations
    # Common Cairo neighborhoods
    cairo_neighborhoods = [
        'new cairo', 'new cairo', 'zamalek', 'maadi', 'heliopolis', 'nasr city',
        'mokattam', '6th october', 'sheikh zayed', 'north coast', 'alexandria',
        'giza', 'downtown', 'garden city', 'dokki', 'mohandessin', 'agouza',
        'zamalek', 'tagamo3', 'rehab', 'katameya', 'hydepark', 'arabella',
        'south katameya', 'east cairo', 'west cairo'
    ]
    
    for neighborhood in cairo_neighborhoods:
        if neighborhood in user_lower:
            requirements['neighborhoods'].append(neighborhood.title())
    
    # If no specific neighborhood, check for general location terms
    if not requirements['neighborhoods']:
        if 'cairo' in user_lower:
            requirements['neighborhoods'] = ['Cairo']  # Will search all Cairo
    
    # Extract investment type
    if any(word in user_lower for word in ['rental', 'rent', 'income', 'yield']):
        requirements['investment_type'] = 'rental'
    elif any(word in user_lower for word in ['flip', 'renovate', 'resell', 'quick']):
        requirements['investment_type'] = 'flip'
    elif any(word in user_lower for word in ['long term', 'long-term', 'hold', 'appreciation']):
        requirements['investment_type'] = 'long_term'
    
    # Extract room requirements
    rooms_match = re.search(r'(\d+)\s*(?:bedroom|room|br)', user_lower)
    if rooms_match:
        rooms = int(rooms_match.group(1))
        requirements['rooms_min'] = rooms
        requirements['rooms_max'] = rooms
    
    # Extract size requirements
    size_match = re.search(r'(\d+)\s*(?:sqm|m²|square meter)', user_lower)
    if size_match:
        size = float(size_match.group(1))
        requirements['size_min'] = size
    
    return requirements


def retrieve_comparables(requirements: Dict[str, Any], top_k: int = 10) -> List[Dict[str, Any]]:
    """
    Retrieve comparable properties using vector search + SQL filters.
    
    Args:
        requirements: Parsed requirements from get_user_requirements
        top_k: Number of results to return
    
    Returns:
        List of property dictionaries with metadata
    """
    # Build query text for vector search
    query_parts = []
    
    if requirements['neighborhoods']:
        query_parts.append(f"Location: {', '.join(requirements['neighborhoods'])}")
    
    if requirements['investment_type'] == 'rental':
        query_parts.append("rental income property investment")
    elif requirements['investment_type'] == 'flip':
        query_parts.append("renovation flip property")
    
    if requirements['rooms_min']:
        query_parts.append(f"{requirements['rooms_min']} bedroom apartment")
    
    query_text = ". ".join(query_parts) if query_parts else "property for sale"
    
    # Vector search in Pinecone
    listings = []
    
    if pinecone_index and openai_client:
        try:
            # Generate query embedding
            response = openai_client.embeddings.create(
                model="text-embedding-3-small",
                input=query_text
            )
            query_embedding = response.data[0].embedding
            
            # Search Pinecone (reduced initial fetch for speed)
            search_results = pinecone_index.query(
                vector=query_embedding,
                top_k=min(top_k * 2, 30),  # Cap at 30 for faster processing
                include_metadata=True
            )
            
            # Convert to list of dicts
            for match in search_results.matches:
                listing = match.metadata.copy()
                listing['vector_id'] = match.id
                listing['similarity_score'] = match.score
                listings.append(listing)
        except Exception as e:
            print(f"⚠️  Pinecone search error: {e}")
    
    # If no Pinecone results, fall back to SQL
    if not listings:
        query = """
        SELECT * FROM (
            SELECT * FROM properties
            UNION ALL
            SELECT * FROM aqarmap_properties
        ) combined_listings
        WHERE title IS NOT NULL AND title != ''
        """
        
        query += " LIMIT " + str(min(top_k * 2, 30))  # Cap at 30 for faster processing
        
        try:
            df = pd.read_sql(query, engine)
            listings = df.to_dict('records')
            # Add dummy similarity scores for SQL results
            for listing in listings:
                listing['similarity_score'] = 0.5
        except Exception as e:
            print(f"⚠️  SQL query error: {e}")
            return []
    
    # Apply filters
    filtered_listings = []
    
    for listing in listings:
        # Filter by budget
        if requirements['budget_max'] or requirements['budget_min']:
            price_str = str(listing.get('price', '')).replace('EGP', '').replace(',', '').strip()
            try:
                price = float(re.search(r'[\d.]+', price_str).group(0)) if price_str else None
                if price:
                    if requirements['budget_max'] and price > requirements['budget_max']:
                        continue
                    if requirements['budget_min'] and price < requirements['budget_min']:
                        continue
            except:
                pass
        
        # Filter by rooms
        if requirements['rooms_min']:
            rooms_str = str(listing.get('rooms', '')).lower()
            rooms_match = re.search(r'(\d+)', rooms_str)
            if rooms_match:
                rooms = int(rooms_match.group(1))
                if rooms < requirements['rooms_min']:
                    continue
        
        # Filter by size
        if requirements['size_min']:
            size_str = str(listing.get('size', '')).lower().replace('sqm', '')
            size_match = re.search(r'(\d+)', size_str)
            if size_match:
                size = float(size_match.group(1))
                if size < requirements['size_min']:
                    continue
        
        # Filter by neighborhood (if specified)
        if requirements['neighborhoods'] and requirements['neighborhoods'] != ['Cairo']:
            location = str(listing.get('location', '')).lower()
            title = str(listing.get('title', '')).lower()
            # Check both location and title for neighborhood matches
            location_text = location + ' ' + title
            if not any(n.lower() in location_text for n in requirements['neighborhoods']):
                continue
        
        filtered_listings.append(listing)
        
        if len(filtered_listings) >= top_k:
            break
    
    return filtered_listings


def compute_numeric_insights(listings: List[Dict[str, Any]], max_properties: int = 10) -> List[Dict[str, Any]]:
    """
    Compute numeric insights: predicted price, ROI metrics, cap rate, etc.
    Optimized to process fewer properties for faster responses.
    
    Args:
        listings: List of property dictionaries
        max_properties: Maximum number of properties to analyze (default: 10 for speed)
    
    Returns:
        List of listings with added insights:
        - predicted_price
        - price_diff
        - tag (Underpriced/Overpriced/Fair)
        - cap_rate (estimated)
        - roi_estimate
        - price_per_sqm
    """
    if not price_model:
        print("⚠️  Price model not available, skipping predictions")
        return listings[:max_properties]  # Return limited set even without model
    
    # Limit the number of properties to analyze for faster processing
    listings_to_analyze = listings[:max_properties]
    enriched_listings = []
    
    for listing in listings_to_analyze:
        enriched = listing.copy()
        
        try:
            # Extract numeric values
            size_str = str(listing.get('size', '')).lower().replace('sqm', '')
            size_match = re.search(r'(\d+)', size_str)
            size = float(size_match.group(1)) if size_match else None
            
            rooms_str = str(listing.get('rooms', '')).lower()
            rooms_match = re.search(r'(\d+)', rooms_str)
            rooms = float(rooms_match.group(1)) if rooms_match else None
            
            lat = listing.get('latitude')
            lng = listing.get('longitude')
            
            # Get current price
            price_str = str(listing.get('price', '')).replace('EGP', '').replace(',', '').strip()
            price_match = re.search(r'[\d.]+', price_str)
            current_price = float(price_match.group(0)) if price_match else None
            
            # Predict price if we have all required fields
            if size and rooms and lat and lng:
                predicted_price = predict_price(price_model, size, rooms, lat, lng)
                enriched['predicted_price'] = predicted_price
                
                if current_price:
                    price_diff = current_price - predicted_price
                    enriched['price_diff'] = price_diff
                    enriched['tag'] = tag_listing(current_price, predicted_price)
                    
                    # Calculate price per sqm
                    enriched['price_per_sqm'] = current_price / size if size > 0 else None
                    
                    # Use financial_metrics to compute comprehensive metrics
                    location = str(listing.get('location', ''))
                    rooms_int = int(rooms) if rooms else None
                    
                    metrics = compute_property_metrics(
                        purchase_price=current_price,
                        predicted_price=predicted_price,
                        location=location,
                        size_sqm=size,
                        rooms=rooms_int,
                        rental_yield_percent=5.0,  # Default 5% rental yield
                        expenses_annual=None,  # Will be estimated
                        appreciation_rate=3.0  # Default 3% annual appreciation
                    )
                    
                    # Add all metrics to enriched listing
                    enriched['estimated_annual_rent'] = metrics['estimated_annual_rent']
                    enriched['estimated_expenses_annual'] = metrics['estimated_expenses_annual']
                    enriched['estimated_cap_rate'] = metrics['cap_rate']
                    enriched['net_income_annual'] = metrics['net_income_annual']
                    enriched['roi_estimate'] = metrics['roi']
                    enriched['total_return_5yr'] = metrics['total_return_5yr']
                    enriched['price_discount_percent'] = metrics.get('price_discount_percent')
                    
                    # Additional ROI calculation for underpriced properties
                    if enriched['tag'] == 'Underpriced' and price_diff < 0:
                        potential_gain = abs(price_diff)
                        enriched['potential_appreciation_roi'] = (potential_gain / current_price) * 100 if current_price > 0 else None
                    else:
                        enriched['potential_appreciation_roi'] = 0
                else:
                    enriched['predicted_price'] = predicted_price
                    enriched['tag'] = 'Unknown'
            else:
                enriched['predicted_price'] = None
                enriched['tag'] = 'Insufficient Data'
        
        except Exception as e:
            print(f"⚠️  Error computing insights for listing: {e}")
            enriched['predicted_price'] = None
            enriched['tag'] = 'Error'
        
        enriched_listings.append(enriched)
    
    return enriched_listings


def is_property_query(user_input: str) -> bool:
    """
    Determine if a user query is property-related or conversational.
    Returns True only if the query clearly contains property-related intent.
    
    Args:
        user_input: User's natural language query
    
    Returns:
        True if the query is property-related, False if it's conversational
    """
    user_lower = user_input.lower().strip()
    
    # Explicit conversational patterns - these are NEVER property queries
    conversational_patterns = [
        r'^(hello|hi|hey|greetings)',
        r'how are you',
        r'what can you do',
        r'who are you',
        r'what is this',
        r'what\'s this',
        r'^thanks?',
        r'^thank you',
        r'^(bye|goodbye)',
        r'good (morning|afternoon|evening)',
        r'nice to meet',
        r'^help$',
        r'^what$',
        r'^how$',
    ]
    
    for pattern in conversational_patterns:
        if re.search(pattern, user_lower):
            return False
    
    # Strong property-related keywords that indicate property intent
    strong_property_keywords = [
        'property', 'properties', 'apartment', 'house', 'villa', 'real estate',
        'investment', 'buy', 'purchase', 'rent', 'rental', 'sell', 'price',
        'budget', 'bedroom', 'room', 'sqm', 'million', 'egp', 'roi', 'yield',
        'cap rate', 'flip', 'appreciation', 'listing', 'for sale', 'on sale',
        'looking for', 'interested in', 'want to buy', 'want to invest',
        'properties in', 'apartments in', 'show me properties', 'find properties'
    ]
    
    # Check if query contains strong property keywords
    if any(keyword in user_lower for keyword in strong_property_keywords):
        return True
    
    # Check if query contains numbers with property context (e.g., "5 million", "3 bedroom")
    if re.search(r'\d+\s*(?:million|m|egp|bedroom|room|br|sqm|m²)', user_lower):
        return True
    
    # Location mentions with property context
    location_keywords = ['cairo', 'giza', 'maadi', 'new cairo', 'zamalek', 
                        'heliopolis', 'nasr city', '6th october', 'sheikh zayed']
    if any(loc in user_lower for loc in location_keywords):
        # Only property query if combined with property-related words
        property_context_words = ['in', 'at', 'near', 'around', 'properties', 'apartments', 
                                 'buy', 'rent', 'investment', 'find', 'search', 'show']
        if any(word in user_lower for word in property_context_words):
            return True
    
    # Very short queries (1-2 words) without property keywords are conversational
    words = user_lower.split()
    if len(words) <= 2:
        return False
    
    # Questions without property keywords are conversational
    question_starters = ['what', 'how', 'why', 'when', 'where', 'who', 'can you', 'do you', 'are you', 'tell me']
    if any(user_lower.startswith(qw) for qw in question_starters):
        if not any(keyword in user_lower for keyword in strong_property_keywords):
            return False
    
    # Default to conversational (better UX - we can ask for clarification)
    return False


def synthesize_recommendation(context: Dict[str, Any]) -> str:
    """
    Generate human-readable recommendation summary.
    This will be called by the LLM chain.
    
    Args:
        context: Dictionary with:
            - user_goals: str
            - top_listings: List[Dict] with insights
    
    Returns:
        Formatted string summary for LLM
    """
    listings = context.get('top_listings', [])
    
    if not listings:
        return "No matching properties found."
    
    # Sort by ROI or tag (prioritize underpriced)
    def sort_key(listing):
        tag_priority = {'Underpriced': 3, 'Fair': 2, 'Overpriced': 1, 'Unknown': 0}
        tag = listing.get('tag', 'Unknown')
        roi = listing.get('roi_estimate', 0) or 0
        return (tag_priority.get(tag, 0), roi)
    
    sorted_listings = sorted(listings, key=sort_key, reverse=True)
    top_5 = sorted_listings[:5]  # Reduced from 10 to 5 for faster LLM processing
    
    # Format summary (shorter for faster LLM processing)
    summary_lines = []
    summary_lines.append(f"Found {len(listings)} properties. Top {len(top_5)} recommendations:\n")
    
    for i, listing in enumerate(top_5, 1):
        title = listing.get('title', 'N/A')[:60]
        price = listing.get('price', 'N/A')
        location = listing.get('location', 'N/A')
        predicted = listing.get('predicted_price')
        tag = listing.get('tag', 'Unknown')
        roi = listing.get('roi_estimate', 0)
        cap_rate = listing.get('estimated_cap_rate', 0)
        
        line = f"{i}. {title}\n"
        line += f"   Price: {price}"
        if predicted:
            line += f" | Predicted: {predicted:,.0f} EGP"
        line += f"\n   Location: {location}\n"
        line += f"   Tag: {tag}"
        if roi:
            line += f" | Potential ROI: {roi:.1f}%"
        if cap_rate:
            line += f" | Est. Cap Rate: {cap_rate:.2f}%"
        line += "\n"
        
        summary_lines.append(line)
    
    return "\n".join(summary_lines)

