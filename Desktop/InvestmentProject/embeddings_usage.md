# Property Listings Embeddings & Pinecone Setup

This guide explains how to generate embeddings for property listings and upsert them into Pinecone vector database.

## Prerequisites

1. **Pinecone Account**: Sign up at [pinecone.io](https://www.pinecone.io) and get your API key
2. **OpenAI API Key** (optional, for OpenAI embeddings): Get from [platform.openai.com](https://platform.openai.com)
3. **Environment Variables**: Create a `.env` file or set environment variables

## Setup

### 1. Install Dependencies

```bash
source venv/bin/activate
pip install pinecone openai
# Optional: pip install sentence-transformers (for free embeddings, requires torch)
```

### 2. Set Environment Variables

Create a `.env` file in your project root:

```env
# Required
PINECONE_API_KEY=your_pinecone_api_key_here

# Optional (for OpenAI embeddings)
OPENAI_API_KEY=your_openai_api_key_here

# Optional (defaults shown)
DB_URL=postgresql://malak.abdelhamid@localhost:5432/real_estate
PINECONE_INDEX_NAME=property-listings
EMBEDDING_MODEL=openai  # or "sentence-transformers"
```

Or export them in your shell:

```bash
export PINECONE_API_KEY="your_pinecone_api_key_here"
export OPENAI_API_KEY="your_openai_api_key_here"  # Optional
```

## Usage

### Basic Usage

Run the script to generate embeddings and upsert all listings:

```bash
python embeddings.py
```

### Using as a Module

```python
from embeddings import (
    initialize_pinecone,
    upsert_listings_to_pinecone,
    prepare_listing_text,
    create_text_embedding
)
import pandas as pd
from sqlalchemy import create_engine

# Load your listings
engine = create_engine("postgresql://user@localhost:5432/real_estate")
df = pd.read_sql("SELECT * FROM cleaned_properties", engine)

# Initialize Pinecone
pc, index = initialize_pinecone(index_name="property-listings")

# Initialize embedding model
from openai import OpenAI
openai_client = OpenAI(api_key="your-api-key")

# Upsert listings
stats = upsert_listings_to_pinecone(
    df=df,
    index=index,
    embedding_model="openai",
    openai_client=openai_client
)

print(f"Successfully upserted {stats['successful']} listings")
```

## Embedding Models

### OpenAI (Recommended)
- **Model**: `text-embedding-3-small`
- **Dimensions**: 1536
- **Cost**: ~$0.02 per 1M tokens
- **Quality**: High

### Sentence Transformers (Free)
- **Model**: `all-MiniLM-L6-v2`
- **Dimensions**: 384
- **Cost**: Free (runs locally)
- **Quality**: Good

To use sentence-transformers:

```bash
pip install sentence-transformers torch
```

Then set `EMBEDDING_MODEL=sentence-transformers` in your `.env` file.

## What Gets Embedded

The script combines the following fields into a searchable text:
- Title
- Location
- Size
- Rooms
- Bedrooms
- Price

Example: `"Title: Apartment for sale. Location: Cairo. Size: 120 sqm. Rooms: 2 rooms. Bedrooms: 2. Price: EGP 2,170,000"`

## Metadata Stored

Each vector in Pinecone includes metadata:
- `title`: Property title
- `location`: Property location
- `price`: Property price
- `size`: Property size
- `rooms`: Number of rooms
- `beds`: Number of bedrooms
- `latitude`: Latitude coordinate
- `longitude`: Longitude coordinate
- `date`: Listing date

## Querying Pinecone

After upserting, you can query for similar properties:

```python
from pinecone import Pinecone
from embeddings import create_text_embedding
from openai import OpenAI

# Initialize
pc = Pinecone(api_key="your-api-key")
index = pc.Index("property-listings")
openai_client = OpenAI(api_key="your-openai-key")

# Create query embedding
query_text = "3 bedroom apartment in Cairo, 150 sqm, under 5 million EGP"
query_embedding = create_text_embedding(query_text, "openai", openai_client)

# Search
results = index.query(
    vector=query_embedding,
    top_k=10,
    include_metadata=True
)

# Display results
for match in results['matches']:
    print(f"Score: {match['score']:.3f}")
    print(f"Title: {match['metadata']['title']}")
    print(f"Price: {match['metadata']['price']}")
    print(f"Location: {match['metadata']['location']}")
    print("---")
```

## Troubleshooting

### "PINECONE_API_KEY not found"
- Make sure you've set the environment variable or added it to `.env`
- Restart your terminal/IDE after setting environment variables

### "Index dimension mismatch"
- OpenAI embeddings: 1536 dimensions
- Sentence-transformers: 384 dimensions
- Make sure your Pinecone index was created with the correct dimension

### Rate Limits
- OpenAI: Check your API usage limits
- Pinecone: Free tier has rate limits, consider upgrading for production

## Next Steps

1. Set up your Pinecone account and get API key
2. Configure environment variables
3. Run `python embeddings.py` to upsert your listings
4. Build a search interface using the query examples above






