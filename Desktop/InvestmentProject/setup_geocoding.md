# Google Maps Geocoding Setup

## 🗺️ **What This Adds**

Your real estate scraper now automatically geocodes property locations to get latitude and longitude coordinates using the Google Maps Geocoding API.

## 🔑 **Setup Instructions**

### 1. Get Google Maps API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the **Geocoding API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Geocoding API"
   - Click "Enable"
4. Create credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "API Key"
   - Copy your API key

### 2. Set Environment Variable

Add your API key to your shell profile:

```bash
# Add to ~/.zshrc, ~/.bash_profile, or ~/.bashrc
export GOOGLE_MAPS_API_KEY="YOUR_API_KEY_HERE"
```

Or create a `.env` file in your project directory:
```
GOOGLE_MAPS_API_KEY=YOUR_API_KEY_HERE
```

### 3. Restart Your Shell
```bash
source ~/.zshrc  # or ~/.bash_profile
```

## 🧪 **Test the Setup**

```bash
cd /Users/malakabdelhamid/Desktop/InvestmentProject
source venv/bin/activate
python3 -c "
import os
from scraper import get_coordinates
os.environ['GOOGLE_MAPS_API_KEY'] = 'YOUR_API_KEY_HERE'
lat, lng = get_coordinates('Cairo, Egypt')
print(f'Cairo coordinates: {lat}, {lng}')
"
```

## 📊 **Database Changes**

Your database now includes these new columns:
- `latitude DECIMAL(10, 8)` - Latitude coordinate
- `longitude DECIMAL(11, 8)` - Longitude coordinate

## 💰 **API Costs**

- Geocoding API: $5 per 1,000 requests
- Free tier: 40,000 requests per month
- Your scraper makes ~100-200 geocoding requests per run

## 🔧 **Troubleshooting**

If geocoding fails:
- Check API key is set correctly
- Verify Geocoding API is enabled
- Check API quotas and billing
- Review logs for specific error messages

The scraper will continue working even if geocoding fails - locations will just have NULL coordinates.








