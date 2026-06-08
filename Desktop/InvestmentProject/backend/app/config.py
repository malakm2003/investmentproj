"""
Application configuration and environment variables.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DB_URL = os.getenv("DB_URL", "postgresql://malak.abdelhamid@localhost:5432/real_estate")

# JWT Settings
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 days

# API Settings
API_TITLE = "Real Estate Investment Advisor API"
API_DESCRIPTION = "API for getting personalized real estate investment recommendations"
API_VERSION = "1.0.0"

# CORS Settings
CORS_ORIGINS = ["*"]  # In production, replace with specific origins

# ML Model Settings
MODEL_PATH = "property_price_model.joblib"

