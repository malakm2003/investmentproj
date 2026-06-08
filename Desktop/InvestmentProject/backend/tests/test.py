import os
import requests

api_key = os.getenv("GOOGLE_MAPS_API_KEY")
address = "Maadi, Cairo, Egypt"

url = f"https://maps.googleapis.com/maps/api/geocode/json?address={address}&key={api_key}"
response = requests.get(url)
data = response.json()

if data['status'] == 'OK':
    location = data['results'][0]['geometry']['location']
    print("✅ Success!")
    print("Latitude:", location['lat'])
    print("Longitude:", location['lng'])
else:
    print("❌ Error:", data['status'], data.get('error_message', ''))
