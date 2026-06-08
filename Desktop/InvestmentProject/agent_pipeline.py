"""
LangChain pipeline for real estate investment advisor agent.
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from agent_tools import (
    get_user_requirements,
    retrieve_comparables,
    compute_numeric_insights,
    synthesize_recommendation
)

load_dotenv()

# Initialize LLM
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_KEY:
    raise ValueError("OPENAI_API_KEY not found in environment variables")

llm = ChatOpenAI(
    model="gpt-4o-mini",  # Fast and cost-effective
    temperature=0.0,
    api_key=OPENAI_KEY,
    timeout=30.0,  # Set timeout to prevent hanging
    max_retries=2  # Reduce retries for faster failure
)

# Faster LLM for conversational queries (no need for complex reasoning)
llm_fast = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.3,  # Slightly higher for more natural conversation
    api_key=OPENAI_KEY,
    timeout=15.0,  # Shorter timeout for conversational queries
    max_retries=1
)


def run_investment_advisor(user_input: str) -> str:
    """
    Main function to run the investment advisor pipeline.
    
    Args:
        user_input: User's natural language query
    
    Returns:
        Final recommendation from the LLM
    """
    print("=" * 60)
    print("Real Estate Investment Advisor")
    print("=" * 60)
    print(f"User Query: {user_input}\n")
    
    # Step 1: Parse user requirements
    print("📋 Step 1: Parsing user requirements...")
    requirements = get_user_requirements(user_input)
    if requirements['budget_max'] and requirements['budget_min']:
        print(f"   Budget: {requirements['budget_min']:,.0f} - {requirements['budget_max']:,.0f} EGP")
    elif requirements['budget_max']:
        print(f"   Budget: Up to {requirements['budget_max']:,.0f} EGP")
    elif requirements['budget_min']:
        print(f"   Budget: {requirements['budget_min']:,.0f}+ EGP")
    else:
        print("   Budget: Any")
    print(f"   Neighborhoods: {', '.join(requirements['neighborhoods']) if requirements['neighborhoods'] else 'Any'}")
    print(f"   Investment Type: {requirements['investment_type']}")
    print()
    
    # Step 2: Retrieve comparable properties (reduced for faster processing)
    print("🔍 Step 2: Retrieving comparable properties...")
    listings = retrieve_comparables(requirements, top_k=10)  # Reduced from 20 to 10 for faster processing
    print(f"   Found {len(listings)} properties\n")
    
    if not listings:
        return "❌ No properties found matching your criteria. Please try adjusting your search parameters."
    
    # Step 3: Compute numeric insights
    print("📊 Step 3: Computing numeric insights (predictions, ROI, cap rates)...")
    enriched_listings = compute_numeric_insights(listings)
    print(f"   Analyzed {len(enriched_listings)} properties\n")
    
    # Step 4: Synthesize recommendation summary
    print("📝 Step 4: Synthesizing recommendation summary...")
    context = {
        'user_goals': user_input,
        'top_listings': enriched_listings
    }
    listings_summary = synthesize_recommendation(context)
    print("   Summary prepared\n")
    
    # Step 5: Generate final recommendation using LLM
    print("🤖 Step 5: Generating final recommendation with LLM...")
    
    # Create prompt template
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", "You are an expert real estate investment advisor specializing in the Egyptian market."),
        ("user", """User's investment goals and requirements:
{user_goals}

Here are the top property listings with analysis (id, price, predicted_price, tag, ROI, cap_rate):
{top_listings_summary}

Your task:
1. Provide a ranked recommendation (best to worst) of the top 5 properties
2. For each property, explain:
   - Why it's a good investment opportunity
   - Key strengths and potential risks
   - Investment strategy (rental income, flip, long-term hold)
   - Estimated returns and timeline
3. Provide actionable next steps:
   - Which properties to inspect first
   - What to look for during inspection
   - Suggested offer strategy and negotiation points
   - Due diligence checklist

Format your response clearly with:
- Property rankings (1-5)
- Detailed analysis for each
- Action steps
- Risk assessment

Be specific, data-driven, and practical in your recommendations.""")
    ])
    
    # Create chain
    chain = prompt_template | llm
    
    # Run the chain with timeout handling
    try:
        response = chain.invoke({
            "user_goals": user_input,
            "top_listings_summary": listings_summary
        })
        
        result = response.content if hasattr(response, 'content') else str(response)
    except Exception as e:
        print(f"⚠️  LLM error: {e}")
        # Fallback response
        result = f"Based on your requirements, I found {len(enriched_listings)} properties. Here are the top recommendations based on the analysis."
    
    print("✅ Recommendation generated!\n")
    return result


def run_agent_interactive():
    """
    Interactive mode to chat with the investment advisor.
    """
    print("=" * 60)
    print("Real Estate Investment Advisor - Interactive Mode")
    print("=" * 60)
    print("Enter your investment requirements (or 'quit' to exit)\n")
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye!")
            break
        
        if not user_input:
            continue
        
        try:
            recommendation = run_investment_advisor(user_input)
            print("\n" + "=" * 60)
            print("RECOMMENDATION:")
            print("=" * 60)
            print(recommendation)
            print("\n" + "=" * 60 + "\n")
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


def handle_conversational_query(user_input: str) -> str:
    """
    Handle conversational queries that are not directly property-related.
    Responds conversationally while steering the conversation back to real estate.
    Optimized for fast responses.
    
    Args:
        user_input: User's conversational query
    
    Returns:
        Conversational response that guides back to real estate
    """
    # Create conversational prompt template (shorter for faster processing)
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", """You are a friendly real estate investment advisor for the Egyptian market. 
Respond conversationally (2-3 sentences max) and naturally steer conversations toward real estate investment. 
Be warm and helpful. Always end with a real estate-related question or suggestion."""),
        ("user", "User: {user_query}\n\nRespond briefly and guide toward real estate topics.")
    ])
    
    # Create chain with LLM
    chain = prompt_template | llm
    
    # Run the chain with error handling
    try:
        response = chain.invoke({
            "user_query": user_input
        })
        result = response.content if hasattr(response, 'content') else str(response)
    except Exception as e:
        print(f"⚠️  Conversational LLM error: {e}")
        # Fallback response
        result = "Hello! I'm here to help you with real estate investment opportunities in Egypt. What kind of property are you interested in?"
    
    return result


if __name__ == "__main__":
    # Example usage
    example_query = "I'm looking for a 3 bedroom apartment in New Cairo under 5 million EGP for rental income"
    
    print("Running example query...\n")
    result = run_investment_advisor(example_query)
    
    print("\n" + "=" * 60)
    print("FINAL RECOMMENDATION:")
    print("=" * 60)
    print(result)
    
    # Uncomment to run in interactive mode:
    # run_agent_interactive()

