"""
Utility functions for LLM response parsing and recommendation enrichment.
"""
import re
from typing import List, Dict, Any
from app.schemas.advisor_schema import PropertyRecommendation


def parse_llm_response_to_structured(llm_text: str, enriched_listings: List[Dict]) -> Dict[str, Any]:
    """
    Parse LLM text response into structured format.
    Attempts to extract property recommendations, action steps, and risk assessment.
    """
    result = {
        "recommendations": [],
        "action_steps": [],
        "risk_assessment": None,
        "raw_analysis": llm_text
    }
    
    # Try to extract property rankings (look for patterns like "1.", "Property 1", etc.)
    property_patterns = [
        r'(?:^|\n)\s*(\d+)\.\s+(.+?)(?=\n\s*\d+\.|\n\s*Action|$)',
        r'Property\s+(\d+)[:\.]\s*(.+?)(?=Property\s+\d+|Action|$)',
    ]
    
    # Extract numbered recommendations
    for pattern in property_patterns:
        matches = re.finditer(pattern, llm_text, re.MULTILINE | re.DOTALL | re.IGNORECASE)
        for match in matches:
            rank = int(match.group(1))
            content = match.group(2).strip()
            
            # Try to match with enriched listings by extracting key info
            # Look for price, location, or other identifiers in the text
            recommendation = {
                "rank": rank,
                "explanation": content,
                "title": None,
                "location": None,
                "price": None
            }
            
            # Try to extract property details from content
            price_match = re.search(r'([\d,]+)\s*(?:EGP|million|M)', content, re.IGNORECASE)
            if price_match:
                recommendation["price"] = price_match.group(0)
            
            result["recommendations"].append(recommendation)
        
        if result["recommendations"]:
            break
    
    # Extract action steps
    action_section = re.search(r'Action\s+Steps?[:\.]?\s*(.+?)(?=\n\n|Risk|$)', llm_text, re.IGNORECASE | re.DOTALL)
    if action_section:
        action_text = action_section.group(1)
        # Look for bullet points or numbered lists
        action_items = re.findall(r'(?:[-•*]|\d+\.)\s*(.+?)(?=\n(?:[-•*]|\d+\.)|$)', action_text, re.MULTILINE)
        for item in action_items:
            result["action_steps"].append({
                "step": item.strip(),
                "priority": "medium"
            })
    
    # Extract risk assessment
    risk_section = re.search(r'Risk\s+Assessment?[:\.]?\s*(.+?)(?=\n\n|Action|$)', llm_text, re.IGNORECASE | re.DOTALL)
    if risk_section:
        result["risk_assessment"] = risk_section.group(1).strip()
    
    return result


def enrich_recommendations_with_listings(
    parsed_response: Dict[str, Any],
    enriched_listings: List[Dict[str, Any]]
) -> List[PropertyRecommendation]:
    """
    Combine parsed LLM response with actual property data.
    """
    recommendations = []
    
    # Sort listings by ROI or tag priority
    def sort_key(listing):
        tag_priority = {'Underpriced': 3, 'Fair': 2, 'Overpriced': 1, 'Unknown': 0}
        tag = listing.get('tag', 'Unknown')
        roi = listing.get('roi_estimate', 0) or 0
        return (tag_priority.get(tag, 0), roi)
    
    sorted_listings = sorted(enriched_listings, key=sort_key, reverse=True)
    top_listings = sorted_listings[:5]  # Top 5 recommendations
    
    for i, listing in enumerate(top_listings, 1):
        # Try to find matching explanation from parsed response
        explanation = None
        if i <= len(parsed_response["recommendations"]):
            explanation = parsed_response["recommendations"][i-1].get("explanation")
        
        # Extract strengths and risks from explanation if available
        strengths = []
        risks = []
        investment_strategy = None
        estimated_returns = None
        
        if explanation:
            # Try to extract structured info
            strengths_match = re.search(r'Strengths?[:\.]?\s*(.+?)(?=Risks?|Strategy|$)', explanation, re.IGNORECASE | re.DOTALL)
            if strengths_match:
                strengths_text = strengths_match.group(1)
                strengths = [s.strip() for s in re.split(r'[,\n•-]', strengths_text) if s.strip()]
            
            risks_match = re.search(r'Risks?[:\.]?\s*(.+?)(?=Strategy|Returns?|$)', explanation, re.IGNORECASE | re.DOTALL)
            if risks_match:
                risks_text = risks_match.group(1)
                risks = [r.strip() for r in re.split(r'[,\n•-]', risks_text) if r.strip()]
        
        # Safely extract values with proper type handling
        property_id = listing.get('id') or listing.get('vector_id') or f'prop_{i}'
        title = str(listing.get('title', 'N/A'))[:100] if listing.get('title') else 'N/A'
        location = str(listing.get('location', 'N/A')) if listing.get('location') else 'N/A'
        price = str(listing.get('price', 'N/A')) if listing.get('price') else 'N/A'
        
        rec = PropertyRecommendation(
            property_id=str(property_id),
            title=title,
            location=location,
            price=price,
            predicted_price=listing.get('predicted_price') if listing.get('predicted_price') is not None else None,
            price_tag=listing.get('tag') if listing.get('tag') else None,
            price_discount_percent=listing.get('price_discount_percent') if listing.get('price_discount_percent') is not None else None,
            estimated_annual_rent=listing.get('estimated_annual_rent') if listing.get('estimated_annual_rent') is not None else None,
            estimated_cap_rate=listing.get('estimated_cap_rate') if listing.get('estimated_cap_rate') is not None else None,
            roi_estimate=listing.get('roi_estimate') if listing.get('roi_estimate') is not None else None,
            price_per_sqm=listing.get('price_per_sqm') if listing.get('price_per_sqm') is not None else None,
            rooms=str(listing.get('rooms', 'N/A')) if listing.get('rooms') else 'N/A',
            size=str(listing.get('size', 'N/A')) if listing.get('size') else 'N/A',
            explanation=explanation or f"Ranked #{i} based on investment potential",
            strengths=strengths if strengths else None,
            risks=risks if risks else None,
            investment_strategy=investment_strategy,
            estimated_returns=estimated_returns
        )
        recommendations.append(rec)
    
    return recommendations





