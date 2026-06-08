"""
Helper functions to load the trained model and predict property prices for new listings.
"""

import pandas as pd
import joblib
import numpy as np
from typing import Union, List, Dict


def load_model(model_path: str = 'property_price_model.joblib'):
    """
    Load the trained property price prediction model.
    
    Args:
        model_path: Path to the saved model file (default: 'property_price_model.joblib')
    
    Returns:
        Trained LinearRegression model
    """
    try:
        model = joblib.load(model_path)
        print(f"✅ Model loaded successfully from '{model_path}'")
        return model
    except FileNotFoundError:
        raise FileNotFoundError(f"Model file '{model_path}' not found. Please train the model first using model.py")
    except Exception as e:
        raise Exception(f"Error loading model: {e}")


def clean_property_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and prepare property data for prediction (same cleaning logic as training).
    
    Args:
        df: DataFrame with columns: 'size', 'rooms', 'latitude', 'longitude'
            Optional: 'price' (if you want to compare predictions)
    
    Returns:
        Cleaned DataFrame with numeric columns
    """
    df_clean = df.copy()
    
    # Clean and convert size (remove "sqm" and extract numbers)
    if 'size' in df_clean.columns:
        df_clean['size'] = df_clean['size'].astype(str).str.replace('sqm', '', case=False, regex=False)
        df_clean['size'] = pd.to_numeric(df_clean['size'], errors='coerce')
    
    # Clean and convert rooms (remove "rooms" and extract numbers)
    if 'rooms' in df_clean.columns:
        df_clean['rooms'] = df_clean['rooms'].astype(str).str.replace('rooms', '', case=False, regex=False)
        df_clean['rooms'] = pd.to_numeric(df_clean['rooms'], errors='coerce')
    
    # Clean and convert price if present (remove "EGP", commas, and extract numbers)
    if 'price' in df_clean.columns:
        df_clean['price'] = df_clean['price'].astype(str).str.replace('EGP', '', case=False, regex=False)
        df_clean['price'] = df_clean['price'].str.replace(',', '', regex=False)
        df_clean['price'] = pd.to_numeric(df_clean['price'], errors='coerce')
    
    # Convert latitude and longitude to numeric
    if 'latitude' in df_clean.columns:
        df_clean['latitude'] = pd.to_numeric(df_clean['latitude'], errors='coerce')
    if 'longitude' in df_clean.columns:
        df_clean['longitude'] = pd.to_numeric(df_clean['longitude'], errors='coerce')
    
    return df_clean


def predict_price(model, size: float, rooms: float, latitude: float, longitude: float) -> float:
    """
    Predict property price for a single listing.
    
    Args:
        model: Trained model (from load_model())
        size: Property size in sqm
        rooms: Number of rooms
        latitude: Latitude coordinate
        longitude: Longitude coordinate
    
    Returns:
        Predicted price in EGP
    """
    # Create feature array
    features = np.array([[size, rooms, latitude, longitude]])
    prediction = model.predict(features)[0]
    return float(prediction)


def predict_batch(model, df: pd.DataFrame) -> pd.DataFrame:
    """
    Predict prices for multiple properties at once.
    
    Args:
        model: Trained model (from load_model())
        df: DataFrame with columns: 'size', 'rooms', 'latitude', 'longitude'
            Optional: 'price' (if you want to compare predictions)
    
    Returns:
        DataFrame with added 'predicted_price' column
    """
    df_clean = clean_property_data(df)
    
    # Check required columns
    required_cols = ['size', 'rooms', 'latitude', 'longitude']
    missing_cols = [col for col in required_cols if col not in df_clean.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    # Prepare features
    X = df_clean[required_cols]
    
    # Check for missing values
    if X.isnull().any().any():
        print("⚠️  Warning: Some properties have missing values. They will be excluded from predictions.")
        valid_mask = ~X.isnull().any(axis=1)
        df_clean = df_clean[valid_mask].copy()
        X = X[valid_mask]
    
    # Make predictions
    df_clean['predicted_price'] = model.predict(X)
    
    return df_clean


def tag_listing(price: float, predicted_price: float, threshold: float = 0.1) -> str:
    """
    Tag a listing as Underpriced, Overpriced, or Fair based on price difference.
    
    Args:
        price: Actual or listed price
        predicted_price: Model's predicted price
        threshold: Percentage threshold for tagging (default: 0.1 = 10%)
    
    Returns:
        Tag: 'Underpriced', 'Overpriced', or 'Fair'
    """
    price_diff = price - predicted_price
    threshold_amount = threshold * predicted_price
    
    if price_diff < -threshold_amount:
        return 'Underpriced'
    elif price_diff > threshold_amount:
        return 'Overpriced'
    else:
        return 'Fair'


def predict_and_tag(model, df: pd.DataFrame, price_col: str = 'price', threshold: float = 0.1) -> pd.DataFrame:
    """
    Predict prices and tag listings as Underpriced/Overpriced/Fair.
    
    Args:
        model: Trained model (from load_model())
        df: DataFrame with columns: 'size', 'rooms', 'latitude', 'longitude'
            Optional: 'price' column for tagging
        price_col: Name of the price column (default: 'price')
        threshold: Percentage threshold for tagging (default: 0.1 = 10%)
    
    Returns:
        DataFrame with 'predicted_price', 'price_diff', and 'tag' columns
    """
    df_result = predict_batch(model, df)
    
    # Add price difference and tag if price column exists
    if price_col in df_result.columns:
        df_result['price_diff'] = df_result[price_col] - df_result['predicted_price']
        df_result['tag'] = df_result.apply(
            lambda row: tag_listing(row[price_col], row['predicted_price'], threshold),
            axis=1
        )
    else:
        print("ℹ️  No price column found. Predictions made but no tagging performed.")
    
    return df_result


# Example usage
if __name__ == "__main__":
    # Example 1: Predict price for a single property
    print("=" * 60)
    print("Example 1: Single Property Prediction")
    print("=" * 60)
    
    model = load_model()
    
    # Predict for a single property
    predicted = predict_price(
        model=model,
        size=150.0,      # 150 sqm
        rooms=3.0,       # 3 rooms
        latitude=30.0444,  # Cairo coordinates
        longitude=31.2357
    )
    print(f"\nPredicted Price: {predicted:,.0f} EGP")
    
    # Example 2: Predict and tag multiple properties
    print("\n" + "=" * 60)
    print("Example 2: Batch Prediction with Tagging")
    print("=" * 60)
    
    # Create sample data
    sample_data = pd.DataFrame({
        'title': ['Apartment 1', 'Apartment 2', 'Apartment 3'],
        'size': [120, 200, 150],
        'rooms': [2, 4, 3],
        'latitude': [30.0444, 30.0130, 30.0216],
        'longitude': [31.2357, 31.2088, 31.3033],
        'price': [2000000, 8000000, 5000000]  # Optional: for comparison
    })
    
    results = predict_and_tag(model, sample_data)
    
    print("\nResults:")
    print(results[['title', 'size', 'rooms', 'price', 'predicted_price', 'tag']].to_string(index=False))
    
    # Example 3: Predict without actual prices (just predictions)
    print("\n" + "=" * 60)
    print("Example 3: Prediction Only (No Price Comparison)")
    print("=" * 60)
    
    new_listings = pd.DataFrame({
        'title': ['New Listing 1', 'New Listing 2'],
        'size': [180, 250],
        'rooms': [3, 5],
        'latitude': [30.0444, 30.0130],
        'longitude': [31.2357, 31.2088]
    })
    
    predictions_only = predict_batch(model, new_listings)
    print("\nPredictions:")
    print(predictions_only[['title', 'size', 'rooms', 'predicted_price']].to_string(index=False))






