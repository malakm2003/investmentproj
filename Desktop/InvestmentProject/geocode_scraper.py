# geocode_scraper.py
import os
import time
import psycopg2
import requests
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Database connection (same as scraper.py)
conn = psycopg2.connect(
    dbname="real_estate",
    user="malak.abdelhamid",
    password="",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

api_key = os.getenv("GOOGLE_MAPS_API_KEY")

def get_lat_lng(address):
    if not address or not api_key:
        return None, None
    url = f"https://maps.googleapis.com/maps/api/geocode/json?address={address}, Egypt&key={api_key}"
    try:
        r = requests.get(url).json()
        if r['status'] == 'OK':
            loc = r['results'][0]['geometry']['location']
            return loc['lat'], loc['lng']
    except Exception as e:
        logging.error(f"Error geocoding {address}: {e}")
    return None, None

# Update properties table
logging.info("Processing 'properties' table...")
cur.execute("SELECT id, location FROM properties WHERE (latitude IS NULL OR longitude IS NULL) AND location IS NOT NULL;")
properties = cur.fetchall()

for prop_id, location in properties:
    lat, lng = get_lat_lng(location)
    if lat and lng:
        cur.execute("""
            UPDATE properties
            SET latitude = %s, longitude = %s
            WHERE id = %s;
        """, (lat, lng, prop_id))
        conn.commit()
        logging.info(f"✅ Updated properties.id={prop_id} '{location}' → ({lat}, {lng})")
    else:
        logging.warning(f"⚠️ Could not geocode: '{location}' (id={prop_id})")
    time.sleep(0.5)  # Prevent hitting rate limit

# Update aqarmap_properties table
logging.info("Processing 'aqarmap_properties' table...")
cur.execute("SELECT id, location FROM aqarmap_properties WHERE (latitude IS NULL OR longitude IS NULL) AND location IS NOT NULL;")
aqarmap_properties = cur.fetchall()

for prop_id, location in aqarmap_properties:
    lat, lng = get_lat_lng(location)
    if lat and lng:
        cur.execute("""
            UPDATE aqarmap_properties
            SET latitude = %s, longitude = %s
            WHERE id = %s;
        """, (lat, lng, prop_id))
        conn.commit()
        logging.info(f"✅ Updated aqarmap_properties.id={prop_id} '{location}' → ({lat}, {lng})")
    else:
        logging.warning(f"⚠️ Could not geocode: '{location}' (id={prop_id})")
    time.sleep(0.5)  # Prevent hitting rate limit

cur.close()
conn.close()
logging.info("✅ Geocoding complete!")
