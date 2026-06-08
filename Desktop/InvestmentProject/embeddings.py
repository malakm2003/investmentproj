"""
Generate embeddings for property listings and upsert them into Pinecone vector database.
"""

import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from typing import List, Dict, Optional
import time

# Load environment variables
load_dotenv()

# Try to import OpenAI (for OpenAI embeddings)
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️  OpenAI not available. Will use sentence-transformers instead.")

# Try to import sentence-transformers (free alternative)
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

# Import Pinecone
try:
    from pinecone import Pinecone
    PINECONE_AVAILABLE = True
except ImportError:
    PINECONE_AVAILABLE = False
    print("⚠️  Pinecone not available. Please install: pip install pinecone")


def create_text_embedding(text: str, model_name: str = "openai", openai_client=None, st_model=None) -> List[float]:
    """
    Create an embedding for a text string.
    
    Args:
        text: Text to embed
        model_name: "openai" or "sentence-transformers"
        openai_client: OpenAI client instance (if using OpenAI)
        st_model: SentenceTransformer model (if using sentence-transformers)
    
    Returns:
        List of floats representing the embedding vector
    """
    if model_name == "openai" and OPENAI_AVAILABLE and openai_client:
        try:
            response = openai_client.embeddings.create(
                model="text-embedding-3-small",  # or "text-embedding-ada-002"
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error with OpenAI embedding: {e}")
            if SENTENCE_TRANSFORMERS_AVAILABLE:
                print("Falling back to sentence-transformers...")
                return create_text_embedding(text, "sentence-transformers", None, st_model)
            raise
    
    elif model_name == "sentence-transformers" and SENTENCE_TRANSFORMERS_AVAILABLE and st_model:
        embedding = st_model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    else:
        raise ValueError(f"Embedding model '{model_name}' not available. Please install required packages.")


def prepare_listing_text(row: pd.Series) -> str:
    """
    Combine listing fields into a searchable text string for embedding.
    
    Args:
        row: Pandas Series with listing data
    
    Returns:
        Combined text string
    """
    parts = []
    
    if pd.notna(row.get('title')):
        parts.append(f"Title: {row['title']}")
    
    if pd.notna(row.get('location')):
        parts.append(f"Location: {row['location']}")
    
    if pd.notna(row.get('size')):
        parts.append(f"Size: {row['size']}")
    
    if pd.notna(row.get('rooms')):
        parts.append(f"Rooms: {row['rooms']}")
    
    if pd.notna(row.get('beds')):
        parts.append(f"Bedrooms: {int(row['beds'])}")
    
    if pd.notna(row.get('price')):
        parts.append(f"Price: {row['price']}")
    
    return ". ".join(parts)


def prepare_metadata(row: pd.Series) -> Dict:
    """
    Prepare metadata dictionary for Pinecone upsert.
    
    Args:
        row: Pandas Series with listing data
    
    Returns:
        Dictionary of metadata
    """
    metadata = {}
    
    # Add all relevant fields as metadata
    if pd.notna(row.get('title')):
        metadata['title'] = str(row['title'])[:1000]  # Limit length
    
    if pd.notna(row.get('location')):
        metadata['location'] = str(row['location'])
    
    if pd.notna(row.get('price')):
        metadata['price'] = str(row['price'])
    
    if pd.notna(row.get('size')):
        metadata['size'] = str(row['size'])
    
    if pd.notna(row.get('rooms')):
        metadata['rooms'] = str(row['rooms'])
    
    if pd.notna(row.get('beds')):
        metadata['beds'] = int(row['beds'])
    
    if pd.notna(row.get('latitude')):
        metadata['latitude'] = float(row['latitude'])
    
    if pd.notna(row.get('longitude')):
        metadata['longitude'] = float(row['longitude'])
    
    if pd.notna(row.get('date')):
        metadata['date'] = str(row['date'])
    
    return metadata


def initialize_pinecone(api_key: Optional[str] = None, index_name: str = "property-listings", embedding_model: str = "openai") -> tuple:
    """
    Initialize Pinecone connection and create/connect to index.
    
    Args:
        api_key: Pinecone API key (if None, will try to get from env)
        index_name: Name of the Pinecone index
    
    Returns:
        Tuple of (Pinecone client, Index object)
    """
    if not PINECONE_AVAILABLE:
        raise ImportError("Pinecone client not installed. Install with: pip install pinecone")
    
    if api_key is None:
        api_key = os.getenv("PINECONE_API_KEY")
        if not api_key:
            raise ValueError("PINECONE_API_KEY not found in environment variables")
    
    pc = Pinecone(api_key=api_key)
    
    # Check if index exists
    try:
        existing_indexes = [index.name for index in pc.list_indexes()]
    except Exception as e:
        # If list_indexes fails, try to connect directly
        existing_indexes = []
    
    if index_name not in existing_indexes:
        print(f"Creating new Pinecone index: {index_name}")
        # Create index with appropriate dimensions
        # OpenAI text-embedding-3-small: 1536 dimensions
        # sentence-transformers all-MiniLM-L6-v2: 384 dimensions
        # We'll default to 1536 for OpenAI, but you can adjust
        # Determine dimension based on embedding model
        if embedding_model == "sentence-transformers":
            dimension = 384
        else:
            dimension = 1536  # OpenAI default
        
        try:
            from pinecone import ServerlessSpec
            pc.create_index(
                name=index_name,
                dimension=dimension,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region="us-east-1"  # Change to your preferred region
                )
            )
        except ImportError:
            # Fallback for older/newer API versions
            pc.create_index(
                name=index_name,
                dimension=dimension,
                metric="cosine"
            )
        
        print(f"✅ Index '{index_name}' created successfully")
        # Wait for index to be ready
        print("⏳ Waiting for index to be ready...")
        time.sleep(10)
    else:
        print(f"✅ Connected to existing index: {index_name}")
    
    index = pc.Index(index_name)
    return pc, index


def upsert_listings_to_pinecone(
    df: pd.DataFrame,
    index,
    embedding_model: str = "openai",
    batch_size: int = 100,
    openai_client=None,
    st_model=None
) -> Dict:
    """
    Generate embeddings and upsert listings to Pinecone.
    
    Args:
        df: DataFrame with listing data
        index: Pinecone Index object
        embedding_model: "openai" or "sentence-transformers"
        batch_size: Number of records to process in each batch
        openai_client: OpenAI client (if using OpenAI)
        st_model: SentenceTransformer model (if using sentence-transformers)
    
    Returns:
        Dictionary with statistics about the upsert operation
    """
    stats = {
        "total": len(df),
        "successful": 0,
        "failed": 0,
        "errors": []
    }
    
    vectors_to_upsert = []
    
    print(f"\n🔄 Processing {len(df)} listings...")
    print(f"Using embedding model: {embedding_model}")
    
    for idx, row in df.iterrows():
        try:
            # Prepare text for embedding
            text = prepare_listing_text(row)
            
            # Generate embedding
            embedding = create_text_embedding(text, embedding_model, openai_client, st_model)
            
            # Prepare metadata
            metadata = prepare_metadata(row)
            
            # Use listing ID as the vector ID (ensure it's a string)
            vector_id = f"listing_{int(row['id'])}"
            
            # Add to batch
            vectors_to_upsert.append({
                "id": vector_id,
                "values": embedding,
                "metadata": metadata
            })
            
            # Upsert in batches
            if len(vectors_to_upsert) >= batch_size:
                index.upsert(vectors=vectors_to_upsert)
                stats["successful"] += len(vectors_to_upsert)
                print(f"  ✅ Upserted batch of {len(vectors_to_upsert)} vectors...")
                vectors_to_upsert = []
                time.sleep(0.1)  # Small delay to avoid rate limits
        
        except Exception as e:
            stats["failed"] += 1
            stats["errors"].append(f"Row {idx} (ID: {row.get('id', 'unknown')}): {str(e)}")
            print(f"  ❌ Error processing row {idx}: {e}")
    
    # Upsert remaining vectors
    if vectors_to_upsert:
        try:
            index.upsert(vectors=vectors_to_upsert)
            stats["successful"] += len(vectors_to_upsert)
            print(f"  ✅ Upserted final batch of {len(vectors_to_upsert)} vectors...")
        except Exception as e:
            stats["failed"] += len(vectors_to_upsert)
            stats["errors"].append(f"Final batch: {str(e)}")
    
    return stats


def main():
    """
    Main function to load listings, generate embeddings, and upsert to Pinecone.
    """
    # Configuration
    DB_URL = os.getenv("DB_URL", "postgresql://malak.abdelhamid@localhost:5432/real_estate")
    PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "property-listings")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "openai")  # or "sentence-transformers"
    
    print("=" * 60)
    print("Property Listings Embedding & Pinecone Upsert")
    print("=" * 60)
    
    # Initialize embedding model
    openai_client = None
    st_model = None
    
    if EMBEDDING_MODEL == "openai":
        if not OPENAI_AVAILABLE:
            print("⚠️  OpenAI not available. Switching to sentence-transformers...")
            EMBEDDING_MODEL = "sentence-transformers"
        else:
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                print("⚠️  OPENAI_API_KEY not found. Switching to sentence-transformers...")
                EMBEDDING_MODEL = "sentence-transformers"
            else:
                try:
                    openai_client = OpenAI(api_key=api_key)
                    # Test the API with a simple call
                    test_response = openai_client.embeddings.create(
                        model="text-embedding-3-small",
                        input="test"
                    )
                    print("✅ OpenAI client initialized and tested")
                except Exception as e:
                    error_msg = str(e)
                    if "quota" in error_msg.lower() or "429" in error_msg or "insufficient_quota" in error_msg:
                        print("⚠️  OpenAI quota exceeded. Switching to sentence-transformers...")
                        EMBEDDING_MODEL = "sentence-transformers"
                        openai_client = None
                    else:
                        print(f"⚠️  OpenAI error: {e}. Switching to sentence-transformers...")
                        EMBEDDING_MODEL = "sentence-transformers"
                        openai_client = None
    
    if EMBEDDING_MODEL == "sentence-transformers":
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError("sentence-transformers not installed. Install with: pip install sentence-transformers")
        st_model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ SentenceTransformer model loaded: all-MiniLM-L6-v2")
    
    # Load listings from database
    print(f"\n📊 Loading listings from database...")
    engine = create_engine(DB_URL)
    
    # Load from cleaned_properties or combine both tables
    query = """
    SELECT * FROM (
        SELECT * FROM properties
        UNION ALL
        SELECT * FROM aqarmap_properties
    ) combined_listings
    WHERE title IS NOT NULL AND title != ''
    ORDER BY id;
    """
    
    df = pd.read_sql(query, engine)
    print(f"✅ Loaded {len(df)} listings")
    
    if len(df) == 0:
        print("⚠️  No listings found. Exiting.")
        return
    
    # Initialize Pinecone (pass embedding model to set correct dimension)
    print(f"\n🔌 Connecting to Pinecone...")
    pc, index = initialize_pinecone(index_name=PINECONE_INDEX_NAME, embedding_model=EMBEDDING_MODEL)
    
    # Upsert listings
    print(f"\n🚀 Starting upsert process...")
    stats = upsert_listings_to_pinecone(
        df=df,
        index=index,
        embedding_model=EMBEDDING_MODEL,
        batch_size=100,
        openai_client=openai_client,
        st_model=st_model
    )
    
    # Print summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"Total listings processed: {stats['total']}")
    print(f"✅ Successfully upserted: {stats['successful']}")
    print(f"❌ Failed: {stats['failed']}")
    
    if stats['errors']:
        print(f"\nErrors encountered:")
        for error in stats['errors'][:10]:  # Show first 10 errors
            print(f"  - {error}")
        if len(stats['errors']) > 10:
            print(f"  ... and {len(stats['errors']) - 10} more errors")
    
    # Get index stats
    try:
        index_stats = index.describe_index_stats()
        print(f"\n📈 Pinecone Index Stats:")
        if isinstance(index_stats, dict):
            print(f"  Total vectors: {index_stats.get('total_vector_count', 'N/A')}")
        else:
            print(f"  Index stats: {index_stats}")
    except Exception as e:
        print(f"\n⚠️  Could not retrieve index stats: {e}")
    
    print("\n✅ Process complete!")


if __name__ == "__main__":
    main()

