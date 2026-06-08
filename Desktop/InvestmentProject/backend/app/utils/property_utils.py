"""
Utility functions for property data processing and database queries.
"""
import re
import sys
from pathlib import Path
from typing import Optional, List, Dict, Any
import pandas as pd
from sqlalchemy import text

# Add project root to path to import modules
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from predict_helper import load_model, predict_price, tag_listing
from financial_metrics import compute_property_metrics
from app.database import engine

# Load ML model (cached)
_price_model = None

def _get_price_model():
    """Get or load the price prediction model."""
    global _price_model
    if _price_model is None:
        try:
            _price_model = load_model()
        except Exception as e:
            print(f"⚠️  Price prediction model not available: {e}")
            _price_model = None
    return _price_model


def parse_price(price_str: str) -> Optional[float]:
    """Parse price string to float."""
    if not price_str:
        return None
    try:
        price_str = str(price_str).replace('EGP', '').replace(',', '').strip()
        match = re.search(r'[\d.]+', price_str)
        return float(match.group(0)) if match else None
    except:
        return None


def parse_size(size_str: str) -> Optional[float]:
    """Parse size string to float."""
    if not size_str:
        return None
    try:
        size_str = str(size_str).lower().replace('sqm', '').strip()
        match = re.search(r'(\d+)', size_str)
        return float(match.group(1)) if match else None
    except:
        return None


def parse_rooms(rooms_str: str) -> Optional[int]:
    """Parse rooms string to int."""
    if not rooms_str:
        return None
    try:
        rooms_str = str(rooms_str).lower()
        match = re.search(r'(\d+)', rooms_str)
        return int(match.group(1)) if match else None
    except:
        return None


def get_property_by_id(property_id: str) -> Optional[Dict[str, Any]]:
    """Get a property by ID (format: table_name:id or just id)."""
    try:
        # Parse property ID
        if ':' in property_id:
            table_name, prop_id = property_id.split(':', 1)
        else:
            # Try both tables
            table_name = None
            prop_id = property_id
        
        if table_name:
            tables = [table_name]
        else:
            tables = ['properties', 'aqarmap_properties']
        
        for table in tables:
            if table not in ['properties', 'aqarmap_properties']:
                continue
            
            query = text(f"SELECT *, '{table}' as table_name FROM {table} WHERE id = :id LIMIT 1")
            df = pd.read_sql(query, engine, params={"id": prop_id})
            
            if not df.empty:
                return df.iloc[0].to_dict()
        
        return None
    except Exception as e:
        print(f"Error getting property by ID: {e}")
        return None


def enrich_property_with_insights(prop_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Enrich property with ML predictions and financial metrics."""
    enriched = prop_dict.copy()
    
    price_model = _get_price_model()
    if not price_model:
        return enriched
    
    try:
        size = parse_size(prop_dict.get('size'))
        rooms = parse_rooms(prop_dict.get('rooms'))
        lat = prop_dict.get('latitude')
        lng = prop_dict.get('longitude')
        current_price = parse_price(prop_dict.get('price'))
        
        # Predict price if we have all required fields
        if size and rooms and lat and lng:
            predicted_price = predict_price(price_model, size, rooms, lat, lng)
            enriched['predicted_price'] = predicted_price
            
            if current_price:
                enriched['price_tag'] = tag_listing(current_price, predicted_price)
                price_diff = predicted_price - current_price
                enriched['price_discount_percent'] = (price_diff / predicted_price) * 100 if predicted_price > 0 else None
                enriched['price_per_sqm'] = current_price / size if size > 0 else None
                
                # Compute financial metrics
                location = str(prop_dict.get('location', ''))
                rooms_int = int(rooms) if rooms else None
                
                metrics = compute_property_metrics(
                    purchase_price=current_price,
                    predicted_price=predicted_price,
                    location=location,
                    size_sqm=size,
                    rooms=rooms_int,
                    rental_yield_percent=5.0,
                    expenses_annual=None,
                    appreciation_rate=3.0
                )
                
                enriched['estimated_annual_rent'] = metrics.get('estimated_annual_rent')
                enriched['estimated_expenses_annual'] = metrics.get('estimated_expenses_annual')
                enriched['estimated_cap_rate'] = metrics.get('cap_rate')
                enriched['roi_estimate'] = metrics.get('roi')
    except Exception as e:
        print(f"Error enriching property: {e}")
    
    return enriched


def get_comparable_properties(property_id: str, top_k: int = 10) -> List[Dict[str, Any]]:
    """Get comparable properties for a given property."""
    property_data = get_property_by_id(property_id)
    if not property_data:
        return []
    
    try:
        size = parse_size(property_data.get('size'))
        rooms = parse_rooms(property_data.get('rooms'))
        lat = property_data.get('latitude')
        lng = property_data.get('longitude')
        location = str(property_data.get('location', '')).lower()
        current_price = parse_price(property_data.get('price'))
        exclude_id = property_data.get('id')
        exclude_table = property_data.get('table_name', 'properties')
        
        if not all([size, rooms, lat, lng]):
            return []
        
        # Build query to find similar properties
        # Similar size (±20%), similar rooms, similar location (within ~5km), similar price (±30%)
        size_min = size * 0.8
        size_max = size * 1.2
        price_min = current_price * 0.7 if current_price else None
        price_max = current_price * 1.3 if current_price else None
        
        # Query both tables, excluding the current property
        all_properties = []
        
        for table in ['properties', 'aqarmap_properties']:
            # Exclude if it's the same table and same ID
            exclude_condition = ""
            params = {}
            if table == exclude_table:
                exclude_condition = "AND id != :exclude_id"
                params['exclude_id'] = exclude_id
            
            query = text(f"""
                SELECT *, '{table}' as table_name FROM {table}
                WHERE size IS NOT NULL AND rooms IS NOT NULL 
                  AND latitude IS NOT NULL AND longitude IS NOT NULL
                  {exclude_condition}
                LIMIT :limit
            """)
            params['limit'] = top_k * 3
            
            df = pd.read_sql(query, engine, params=params)
            
            if not df.empty:
                all_properties.extend(df.to_dict('records'))
        
        # Filter by similarity
        comparable = []
        for prop in all_properties:
            # Skip if it's the same property
            if prop.get('table_name') == exclude_table and prop.get('id') == exclude_id:
                continue
            
            prop_size = parse_size(prop.get('size'))
            prop_rooms = parse_rooms(prop.get('rooms'))
            prop_lat = prop.get('latitude')
            prop_lng = prop.get('longitude')
            prop_price = parse_price(prop.get('price'))
            prop_location = str(prop.get('location', '')).lower()
            
            # Calculate distance (simple Euclidean distance approximation)
            if prop_lat and prop_lng:
                distance = ((lat - prop_lat) ** 2 + (lng - prop_lng) ** 2) ** 0.5
            else:
                distance = 999
            
            # Check similarity criteria
            size_similar = prop_size and size_min <= prop_size <= size_max
            rooms_similar = prop_rooms and abs(prop_rooms - rooms) <= 1
            location_similar = any(n in prop_location for n in location.split() if len(n) > 3) or distance < 0.05
            price_similar = not current_price or not prop_price or (price_min <= prop_price <= price_max)
            
            if (size_similar or rooms_similar) and (location_similar or price_similar):
                comparable.append(prop)
            
            if len(comparable) >= top_k:
                break
        
        # Enrich comparables with insights
        enriched_comps = []
        for comp in comparable[:top_k]:
            enriched_comp = enrich_property_with_insights(comp)
            enriched_comps.append(enriched_comp)
        
        return enriched_comps
    except Exception as e:
        print(f"Error getting comparable properties: {e}")
        import traceback
        traceback.print_exc()
        return []





