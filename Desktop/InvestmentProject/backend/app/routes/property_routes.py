"""
Property endpoints.
"""
import sys
from pathlib import Path
from fastapi import APIRouter, HTTPException
from typing import Optional, List
import pandas as pd
from sqlalchemy import text

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from app.schemas.property_schema import Property, PropertyListResponse
from app.utils.property_utils import (
    parse_price, parse_size, parse_rooms,
    get_property_by_id, enrich_property_with_insights, get_comparable_properties
)
from app.database import engine

router = APIRouter()


@router.get("", response_model=PropertyListResponse)
async def get_properties(
    page: int = 1,
    page_size: int = 50,
    location: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_size: Optional[float] = None,
    max_size: Optional[float] = None,
    rooms: Optional[int] = None,
    table: Optional[str] = None
):
    """
    Get list of properties with optional filtering.
    
    Query parameters:
    - page: Page number (default: 1)
    - page_size: Number of properties per page (default: 50, max: 100)
    - location: Filter by location (case-insensitive partial match)
    - min_price: Minimum price in EGP
    - max_price: Maximum price in EGP
    - min_size: Minimum size in sqm
    - max_size: Maximum size in sqm
    - rooms: Filter by number of rooms
    - table: Filter by table name ('properties' or 'aqarmap_properties')
    """
    try:
        # Limit page size
        page_size = min(page_size, 100)
        offset = (page - 1) * page_size
        
        # Build query
        tables = ['properties', 'aqarmap_properties']
        if table and table in tables:
            tables = [table]
        
        all_properties = []
        
        for table_name in tables:
            # Build WHERE clause
            where_conditions = ["title IS NOT NULL AND title != ''"]
            params = {}
            
            if location:
                where_conditions.append("LOWER(location) LIKE LOWER(:location)")
                params['location'] = f'%{location}%'
            
            where_clause = " AND ".join(where_conditions)
            
            # Query for total count
            count_query = text(f"SELECT COUNT(*) as total FROM {table_name} WHERE {where_clause}")
            count_df = pd.read_sql(count_query, engine, params=params)
            total_count = count_df.iloc[0]['total'] if not count_df.empty else 0
            
            # Query for properties
            query = text(f"""
                SELECT *, '{table_name}' as table_name 
                FROM {table_name} 
                WHERE {where_clause}
                ORDER BY scraped_at DESC
                LIMIT :limit OFFSET :offset
            """)
            params.update({'limit': page_size, 'offset': offset})
            
            df = pd.read_sql(query, engine, params=params)
            
            if not df.empty:
                all_properties.extend(df.to_dict('records'))
        
        # Apply additional filters that require parsing
        filtered_properties = []
        for prop in all_properties:
            # Filter by price
            if min_price or max_price:
                prop_price = parse_price(prop.get('price'))
                if prop_price:
                    if min_price and prop_price < min_price:
                        continue
                    if max_price and prop_price > max_price:
                        continue
                else:
                    continue
            
            # Filter by size
            if min_size or max_size:
                prop_size = parse_size(prop.get('size'))
                if prop_size:
                    if min_size and prop_size < min_size:
                        continue
                    if max_size and prop_size > max_size:
                        continue
                else:
                    continue
            
            # Filter by rooms
            if rooms:
                prop_rooms = parse_rooms(prop.get('rooms'))
                if not prop_rooms or prop_rooms != rooms:
                    continue
            
            filtered_properties.append(prop)
        
        # Enrich properties with insights
        enriched_properties = []
        for prop in filtered_properties[:page_size]:
            enriched = enrich_property_with_insights(prop)
            enriched_properties.append(enriched)
        
        # Convert to Property models
        property_list = []
        for prop in enriched_properties:
            property_list.append(Property(
                id=prop.get('id'),
                table_name=prop.get('table_name'),
                title=prop.get('title'),
                price=prop.get('price'),
                size=prop.get('size'),
                location=prop.get('location'),
                rooms=prop.get('rooms'),
                beds=prop.get('beds'),
                date=prop.get('date'),
                latitude=float(prop.get('latitude')) if prop.get('latitude') is not None else None,
                longitude=float(prop.get('longitude')) if prop.get('longitude') is not None else None,
                scraped_at=str(prop.get('scraped_at')) if prop.get('scraped_at') is not None else None,
                predicted_price=prop.get('predicted_price'),
                price_tag=prop.get('price_tag'),
                price_discount_percent=prop.get('price_discount_percent'),
                estimated_annual_rent=prop.get('estimated_annual_rent'),
                estimated_cap_rate=prop.get('estimated_cap_rate'),
                roi_estimate=prop.get('roi_estimate'),
                price_per_sqm=prop.get('price_per_sqm')
            ))
        
        return PropertyListResponse(
            properties=property_list,
            total=len(filtered_properties),
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in /properties endpoint: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error fetching properties: {str(e)}")


@router.get("/{property_id}", response_model=Property)
async def get_property(property_id: str):
    """
    Get a single property by ID.
    
    Property ID format: 'table_name:id' (e.g., 'properties:123' or 'aqarmap_properties:456')
    Or just the ID number, which will search both tables.
    """
    try:
        prop_dict = get_property_by_id(property_id)
        
        if not prop_dict:
            raise HTTPException(
                status_code=404,
                detail=f"Property with ID '{property_id}' not found"
            )
        
        # Enrich with insights
        enriched = enrich_property_with_insights(prop_dict)
        
        return Property(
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
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in /properties/{{id}} endpoint: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error fetching property: {str(e)}")


@router.get("/{property_id}/comps", response_model=List[Property])
async def get_property_comps(property_id: str, limit: int = 10):
    """
    Get comparable properties for a given property.
    
    Property ID format: 'table_name:id' or just 'id'
    Returns up to 10 similar properties by default (can be adjusted with limit parameter).
    """
    try:
        # Verify property exists
        prop_dict = get_property_by_id(property_id)
        if not prop_dict:
            raise HTTPException(
                status_code=404,
                detail=f"Property with ID '{property_id}' not found"
            )
        
        # Get comparables
        comps = get_comparable_properties(property_id, top_k=min(limit, 20))
        
        # Convert to Property models
        comp_list = []
        for comp in comps:
            comp_list.append(Property(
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
        
        return comp_list
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in /properties/{{id}}/comps endpoint: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error fetching comparables: {str(e)}")





