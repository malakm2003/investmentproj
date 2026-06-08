"""
Advisor/recommendation endpoints.
"""
import sys
import os
from pathlib import Path
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from sqlalchemy.orm import Session
import json

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

load_dotenv()

from agent_pipeline import handle_conversational_query
from agent_tools import (
    get_user_requirements, 
    retrieve_comparables, 
    compute_numeric_insights, 
    is_property_query,
    synthesize_recommendation
)
from app.schemas.advisor_schema import UserProfile, AdvisorResponse, ActionStep
from app.utils.llm_utils import parse_llm_response_to_structured, enrich_recommendations_with_listings
from app.database import get_db
from app.models.chat import Chat, ChatMessage
from app.models.user import User
from app.routes.auth import get_current_user, oauth2_scheme
from fastapi import Security, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.utils.auth_utils import decode_access_token
from app.utils.user_utils import get_user_by_id

router = APIRouter()

# Initialize LLM once at module level for better performance
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_KEY:
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.0,
        api_key=OPENAI_KEY,
        timeout=30.0,
        max_retries=2
    )
else:
    llm = None

# Create an optional bearer token scheme
optional_bearer = HTTPBearer(auto_error=False)


async def get_optional_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_bearer)
) -> Optional[str]:
    """Extract token if present, return None if not authenticated."""
    if credentials:
        return credentials.credentials
    return None


async def get_current_user_optional(
    token: Optional[str] = Depends(get_optional_token),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Get current user if authenticated, otherwise return None."""
    if not token:
        return None
    try:
        payload = decode_access_token(token)
        if payload is None:
            return None
        user_id: int = payload.get("sub")
        if user_id is None:
            return None
        return get_user_by_id(db, user_id)
    except Exception:
        return None


def save_messages_to_chat(
    db: Session,
    chat_id: int,
    user_id: int,
    user_message: str,
    bot_message: str,
    metadata: Optional[dict] = None
):
    """Helper function to save user and bot messages to a chat."""
    try:
        # Verify chat exists and belongs to user
        chat = db.query(Chat).filter(
            Chat.id == chat_id,
            Chat.user_id == user_id
        ).first()
        
        if not chat:
            print(f"⚠️  Chat {chat_id} not found or doesn't belong to user {user_id}")
            return
        
        # Save user message
        user_msg = ChatMessage(
            chat_id=chat_id,
            role="user",
            content=user_message
        )
        db.add(user_msg)
        
        # Save bot message with metadata if provided
        bot_msg = ChatMessage(
            chat_id=chat_id,
            role="bot",
            content=bot_message,
            metadata=json.dumps(metadata) if metadata else None
        )
        db.add(bot_msg)
        
        # Update chat timestamp
        from datetime import datetime
        chat.updated_at = datetime.utcnow()
        
        db.commit()
        print(f"✅ Saved messages to chat {chat_id}")
    except Exception as e:
        db.rollback()
        print(f"⚠️  Failed to save messages to chat: {e}")


@router.post("/", response_model=AdvisorResponse)
async def get_investment_advice(
    profile: UserProfile,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Get personalized real estate investment recommendations or conversational responses.
    
    This endpoint:
    - If the query is property-related: provides property recommendations
    - If the query is conversational: responds conversationally while steering back to real estate
    - Optionally saves messages to a chat if chat_id is provided
    """
    try:
        user_query = profile.query.strip()
        
        # Check if this is a property-related query or conversational
        is_property = is_property_query(user_query)
        print(f"🔍 Query type check: '{user_query}' -> Property query: {is_property}")
        
        if not is_property:
            # Handle conversational query
            print("💬 Handling as conversational query...")
            try:
                conversational_response = handle_conversational_query(user_query)
                print(f"✅ Conversational response generated: {conversational_response[:100]}...")
                
                response = AdvisorResponse(
                    success=True,
                    message=conversational_response,
                    recommendations=[],
                    properties_analyzed=0,
                    requirements_parsed={}
                )
                
                # Save messages to chat if chat_id provided
                if profile.chat_id and current_user and db:
                    save_messages_to_chat(
                        db, profile.chat_id, current_user.id,
                        user_query, conversational_response
                    )
                
                return response
            except Exception as e:
                print(f"⚠️  Error in conversational handler: {e}")
                import traceback
                traceback.print_exc()
                # Fallback response
                return AdvisorResponse(
                    success=True,
                    message="Hello! I'm here to help you with real estate investment opportunities in Egypt. What kind of property are you interested in?",
                    recommendations=[],
                    properties_analyzed=0,
                    requirements_parsed={}
                )
        
        # Step 1: Parse user requirements for property queries
        requirements = get_user_requirements(user_query)
        
        # Override with explicit fields if provided
        if profile.budget_min:
            requirements['budget_min'] = profile.budget_min
        if profile.budget_max:
            requirements['budget_max'] = profile.budget_max
        if profile.neighborhoods:
            requirements['neighborhoods'] = profile.neighborhoods
        if profile.investment_type:
            requirements['investment_type'] = profile.investment_type
        if profile.rooms_min:
            requirements['rooms_min'] = profile.rooms_min
        if profile.rooms_max:
            requirements['rooms_max'] = profile.rooms_max
        if profile.size_min:
            requirements['size_min'] = profile.size_min
        if profile.size_max:
            requirements['size_max'] = profile.size_max
        
        # Step 2: Retrieve comparable properties (optimized for speed)
        listings = retrieve_comparables(requirements, top_k=10)  # Reduced for faster processing
        
        if not listings:
            return AdvisorResponse(
                success=False,
                message="No properties found matching your criteria. Please try adjusting your search parameters.",
                recommendations=[],
                properties_analyzed=0,
                requirements_parsed=requirements
            )
        
        # Step 3: Compute numeric insights (optimized - limit to 10 properties for speed)
        enriched_listings = compute_numeric_insights(listings, max_properties=10)
        
        # Step 4: Generate LLM recommendation (optimized - use existing enriched listings)
        if not llm:
            raise HTTPException(status_code=500, detail="LLM not initialized. Check OPENAI_API_KEY.")
        
        # Create summary from enriched listings (faster than re-running full pipeline)
        context = {
            'user_goals': user_query,
            'top_listings': enriched_listings
        }
        listings_summary = synthesize_recommendation(context)
        
        # Generate LLM response with optimized prompt (shorter for faster processing)
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", "You are an expert real estate investment advisor for the Egyptian market. Be concise and data-driven."),
            ("user", """User goals: {user_goals}

Top properties:
{top_listings_summary}

Provide ranked top 3-5 recommendations with brief explanations. Keep it concise.""")
        ])
        
        chain = prompt_template | llm
        try:
            llm_response = chain.invoke({
                "user_goals": user_query,
                "top_listings_summary": listings_summary
            })
            llm_response_text = llm_response.content if hasattr(llm_response, 'content') else str(llm_response)
        except Exception as e:
            print(f"⚠️  LLM error: {e}")
            llm_response_text = f"Found {len(enriched_listings)} properties matching your criteria. Here are the top recommendations based on the analysis."
        
        # Step 5: Parse and structure the response
        parsed_response = parse_llm_response_to_structured(llm_response_text, enriched_listings)
        recommendations = enrich_recommendations_with_listings(parsed_response, enriched_listings)
        
        # Extract action steps
        action_steps = []
        for step in parsed_response.get("action_steps", []):
            if isinstance(step, dict):
                try:
                    action_steps.append(ActionStep(**step))
                except Exception as e:
                    # If step dict doesn't match, create a simple one
                    action_steps.append(ActionStep(
                        step=step.get("step", str(step)),
                        description=step.get("description", ""),
                        priority=step.get("priority", "medium")
                    ))
            else:
                action_steps.append(ActionStep(step=str(step), description="", priority="medium"))
        
        # Format bot response message
        bot_message = f"Found {len(enriched_listings)} properties matching your criteria. Here are the top recommendations:\n\n{llm_response_text}"
        
        response = AdvisorResponse(
            success=True,
            message=f"Found {len(enriched_listings)} properties matching your criteria. Here are the top recommendations:",
            recommendations=recommendations,
            action_steps=action_steps if action_steps else None,
            risk_assessment=parsed_response.get("risk_assessment"),
            raw_analysis=parsed_response.get("raw_analysis"),
            properties_analyzed=len(enriched_listings),
            requirements_parsed=requirements
        )
        
        # Save messages to chat if chat_id provided
        if profile.chat_id and current_user and db:
            metadata = {
                "recommendations_count": len(recommendations),
                "properties_analyzed": len(enriched_listings),
                "requirements": requirements
            }
            save_messages_to_chat(
                db, profile.chat_id, current_user.id,
                user_query, bot_message, metadata
            )
        
        return response
    
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in /advisor endpoint: {error_details}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}"
        )

