from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import psycopg2
import time
import logging
import re
import os
from datetime import datetime
try:
    import googlemaps  # type: ignore
    GOOGLEMAPS_AVAILABLE = True
except ImportError:
    GOOGLEMAPS_AVAILABLE = False
    logging.warning("Google Maps client not available. Install with: pip install googlemaps")

def normalize_price(price_text):
    """
    Normalize price by removing currency symbols, negotiable text, and extra formatting
    Returns clean numeric price as string or None if invalid
    """
    if not price_text:
        return None
    
    # Convert to string and clean up
    price_str = str(price_text).strip()
    
    if not price_str or price_str.lower() in ['none', 'null', '']:
        return None
    
    # Remove common unwanted text (case insensitive)
    unwanted_texts = [
        'egp', 'le', 'negotiable', 'price:', 'amount:', 'cost:',
        'from', 'starting at', 'up to', 'max', 'minimum',
        'per month', 'monthly', '/month', '/monthly',
        'per year', 'yearly', '/year', '/yearly',
        'per sqm', '/sqm', 'per m²', '/m²',
        'exchange', 'swap', 'barter'
    ]
    
    # Remove unwanted text
    for unwanted in unwanted_texts:
        price_str = re.sub(rf'\b{re.escape(unwanted)}\b', '', price_str, flags=re.IGNORECASE)
    
    # Remove common symbols and extra whitespace
    price_str = re.sub(r'[^\d,.\s]', '', price_str)  # Keep only digits, commas, dots, spaces
    price_str = re.sub(r'\s+', ' ', price_str).strip()  # Normalize whitespace
    
    # Extract the first number found (handles cases like "EGP 1,000,000 negotiable")
    number_match = re.search(r'[\d,]+\.?\d*', price_str)
    
    if number_match:
        clean_number = number_match.group(0)
        # Remove commas for consistency
        clean_number = clean_number.replace(',', '')
        
        # Validate it's a reasonable price (between 1 and 100,000,000 EGP)
        try:
            price_value = float(clean_number)
            if 1 <= price_value <= 100000000:  # Reasonable range for Egyptian real estate
                return clean_number
        except ValueError:
            pass
    
    return None

def parse_bedrooms(rooms_text):
    """
    Parse bedroom information from text and extract numeric count
    Examples: "3 bedrooms" -> 3, "Studio" -> 0, "1 bedroom" -> 1
    Returns integer count of bedrooms or None if not found
    """
    if not rooms_text:
        return None
    
    # Convert to string and clean up
    rooms_str = str(rooms_text).strip().lower()
    
    if not rooms_str or rooms_str in ['none', 'null', '']:
        return None
    
    # Handle studio apartments
    if 'studio' in rooms_str:
        return 0
    
    # Look for patterns like "3 bedrooms", "3br", "3 bed", etc.
    bedroom_patterns = [
        r'(\d+)\s*bedrooms?',        # "3 bedrooms" or "3 bedroom"
        r'(\d+)br',                  # "3br"
        r'(\d+)\s*bed',              # "3 bed"
        r'(\d+)\s*room',             # "3 room" (less common but possible)
    ]
    
    for pattern in bedroom_patterns:
        match = re.search(pattern, rooms_str)
        if match:
            try:
                count = int(match.group(1))
                # Validate reasonable range (0-10 bedrooms)
                if 0 <= count <= 10:
                    return count
            except (ValueError, IndexError):
                continue
    
    # If no pattern matches, try to extract any number from the text
    number_match = re.search(r'\b(\d+)\b', rooms_str)
    if number_match:
        try:
            count = int(number_match.group(1))
            # Only return if it's in reasonable range and the text seems bedroom-related
            bedroom_keywords = ['bed', 'room', 'br']
            if (0 <= count <= 10 and 
                any(keyword in rooms_str for keyword in bedroom_keywords)):
                return count
        except ValueError:
            pass
    
    return None

def get_coordinates(location_text):
    """
    Get latitude and longitude coordinates for a location using Google Maps Geocoding API
    Returns tuple (latitude, longitude) or (None, None) if not found
    """
    if not GOOGLEMAPS_AVAILABLE or not location_text:
        return None, None
    
    # Get API key from environment variable
    api_key = os.getenv('GOOGLE_MAPS_API_KEY')
    if not api_key:
        logging.warning("GOOGLE_MAPS_API_KEY environment variable not set. Skipping geocoding.")
        return None, None
    
    try:
        gmaps = googlemaps.Client(key=api_key)
        
        # Prepare search query - add Egypt context for better results
        search_query = f"{location_text}, Egypt"
        
        # Perform geocoding
        geocode_result = gmaps.geocode(search_query)
        
        if geocode_result:
            location = geocode_result[0]['geometry']['location']
            lat = location['lat']
            lng = location['lng']
            
            logging.info(f"Geocoded '{location_text}' -> ({lat}, {lng})")
            return lat, lng
        else:
            logging.warning(f"No geocoding result for: {location_text}")
            return None, None
            
    except Exception as e:
        logging.error(f"Geocoding failed for '{location_text}': {e}")
        return None, None

def setup_database():
    """Set up database connection and create tables if needed"""
    conn = psycopg2.connect(
        dbname="real_estate",
        user="malak.abdelhamid",
        password="",
        host="localhost",
        port="5432"
    )
    cur = conn.cursor()

    # Create tables if not exist with geolocation columns and beds
    cur.execute("""
    CREATE TABLE IF NOT EXISTS properties (
        id SERIAL PRIMARY KEY,
        title TEXT,
        price TEXT,
        size TEXT,
        location TEXT,
        rooms TEXT,
        beds INTEGER,
        date TEXT,
        latitude DECIMAL(10, 8),
        longitude DECIMAL(11, 8),
        scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS aqarmap_properties (
        id SERIAL PRIMARY KEY,
        title TEXT,
        price TEXT,
        size TEXT,
        location TEXT,
        rooms TEXT,
        beds INTEGER,
        date TEXT,
        latitude DECIMAL(10, 8),
        longitude DECIMAL(11, 8),
        scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Add geolocation columns and beds column to existing tables if they don't exist
    try:
        # Check if latitude column exists in properties table
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='properties' AND column_name='latitude'")
        if not cur.fetchone():
            cur.execute("ALTER TABLE properties ADD COLUMN latitude DECIMAL(10, 8)")
        
        # Check if longitude column exists in properties table  
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='properties' AND column_name='longitude'")
        if not cur.fetchone():
            cur.execute("ALTER TABLE properties ADD COLUMN longitude DECIMAL(11, 8)")
            
        # Check if beds column exists in properties table
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='properties' AND column_name='beds'")
        if not cur.fetchone():
            cur.execute("ALTER TABLE properties ADD COLUMN beds INTEGER")
            
        # Check if latitude column exists in aqarmap_properties table
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='aqarmap_properties' AND column_name='latitude'")
        if not cur.fetchone():
            cur.execute("ALTER TABLE aqarmap_properties ADD COLUMN latitude DECIMAL(10, 8)")
        
        # Check if longitude column exists in aqarmap_properties table
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='aqarmap_properties' AND column_name='longitude'")  
        if not cur.fetchone():
            cur.execute("ALTER TABLE aqarmap_properties ADD COLUMN longitude DECIMAL(11, 8)")
            
        # Check if beds column exists in aqarmap_properties table
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='aqarmap_properties' AND column_name='beds'")
        if not cur.fetchone():
            cur.execute("ALTER TABLE aqarmap_properties ADD COLUMN beds INTEGER")
            
        logging.info("Database schema updated with geolocation and beds columns")
    except psycopg2.Error as e:
        logging.warning(f"Error updating database schema: {e}")
    conn.commit()
    return conn, cur

def check_duplicate(conn, cur, table_name, title, price, location):
    """Check if a property already exists to avoid duplicates"""
    cur.execute(f"""
    SELECT COUNT(*) FROM {table_name} 
    WHERE title = %s AND price = %s AND location = %s
    """, (title, price, location))
    count = cur.fetchone()[0]
    return count > 0

def setup_selenium():
    """Set up Selenium WebDriver with stealth settings"""
    options = Options()
    # Remove headless mode for Aqarmap compatibility
    # options.add_argument("--headless")  # Commented out to avoid Aqarmap blocking
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def scrape_olx(driver, conn, cur):
    """Scrape OLX properties"""
    logging.info("Starting OLX scraping...")
    driver.get("https://www.olx.com.eg/en/properties/")
    time.sleep(5)
    logging.info(f"OLX page title: {driver.title}")

    # Try different selectors to find listings
    possible_selectors = [
        "li.EIR5N",
        "li[data-cy='l-card']",
        ".listing-card",
        "[data-cy='l-card']",
        "article",
        ".ad"
    ]

    olx_listings = []
    for selector in possible_selectors:
        listings = driver.find_elements(By.CSS_SELECTOR, selector)
        if listings:
            logging.info(f"Found {len(listings)} listings with selector: {selector}")
            olx_listings = listings
            break
        else:
            logging.info(f"No listings found with selector: {selector}")

    logging.info(f"Using {len(olx_listings)} OLX listings")

    olx_inserted = 0
    olx_duplicates = 0
    
    for i, listing in enumerate(olx_listings):
        try: title = listing.find_element(By.CSS_SELECTOR, "h2").text
        except: title = None
        try: 
            raw_price = listing.find_element(By.CSS_SELECTOR, "span.ddc1b288").text
            price = normalize_price(raw_price)
            if raw_price != price and price:
                logging.info(f"  Price normalized: '{raw_price}' -> '{price}'")
        except: price = None
        try:
            # Get all spans to extract size and rooms info
            spans = listing.find_elements(By.TAG_NAME, "span")
            size = None
            rooms = None
            
            for span in spans:
                text = span.text.strip()
                # Look for size (contains 'sqm' or 'm²')
                if 'sqm' in text.lower() or 'm²' in text:
                    size = text
                # Look for room count (numbers that are likely room counts)
                elif text.isdigit() and 1 <= int(text) <= 10:
                    if not rooms:  # Take the first reasonable number as room count
                        rooms = f"{text} rooms"
        except: size=rooms=None
        
        # Parse bedroom count from rooms text
        beds = parse_bedrooms(rooms)
        try: 
            # Location might be in the description text - extract from title/description
            location = None
            title_elem = listing.find_element(By.CSS_SELECTOR, "h2")
            title_text = title_elem.text.lower()
            
            # Common location keywords to look for (expanded list)
            location_keywords = [
                'cairo', 'new cairo', 'old cairo',
                'alexandria', 'alex',
                'giza',
                'heliopolis', 'masr el gedida',
                'nasr city', 'madinet nasr',
                'maadi', 'maadi heights',
                'zamalek',
                'sheikh zayed', 'sheikh zayed city', 'new sheikh zayed',
                'madinet nasr', 'madinet nasr city',
                'tagamo3', 'tagamoa', 'tagamoaa', '5th settlement', 'fifth settlement',
                'rehab', 'new rehab', 'al rehab',
                'mokattam', 'mokatam',
                'october', '6th of october', '6 october', '6th october',
                'new administrative capital', 'new capital', 'administrative capital',
                'shorouk', 'al shorouk',
                'new cairo', 'new cairo city',
                'north coast', 'ras el hekma',
                'madinaty', 'el madinaty',
                'mountain view', 'mountain view icity',
                'palm hills', 'palm hills october',
                'sodic', 'sodic eastown',
                'beverly hills', 'beverly hills cairo'
            ]
            
            # Try to find location in title (use word boundaries for better matching)
            for keyword in location_keywords:
                # Use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, title_text, re.IGNORECASE):
                    # Capitalize properly
                    if ' ' in keyword:
                        location = ' '.join(word.capitalize() for word in keyword.split())
                    else:
                        location = keyword.capitalize()
                    break
            
            # If not found in title, try to extract from other parts of the listing
            if not location:
                try:
                    # Look for location in other spans or elements
                    all_text = listing.text.lower()
                    for keyword in location_keywords:
                        pattern = r'\b' + re.escape(keyword) + r'\b'
                        if re.search(pattern, all_text, re.IGNORECASE):
                            if ' ' in keyword:
                                location = ' '.join(word.capitalize() for word in keyword.split())
                            else:
                                location = keyword.capitalize()
                            break
                except:
                    pass
        except: location=None
        try: date = listing.find_element(By.CSS_SELECTOR, "span._2VQU3").text
        except: date=None

        # Get coordinates for the location
        latitude, longitude = get_coordinates(location) if location else (None, None)
        
        logging.info(f"OLX Listing {i+1}: Title={title}, Price={price}, Location={location}, Rooms={rooms}, Beds={beds}, Coords=({latitude}, {longitude})")
        
        # Check for duplicates before inserting
        if not check_duplicate(conn, cur, "properties", title, price, location):
            cur.execute("""
            INSERT INTO properties (title, price, size, location, rooms, beds, date, latitude, longitude)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (title, price, size, location, rooms, beds, date, latitude, longitude))
            olx_inserted += 1
        else:
            olx_duplicates += 1
            logging.info(f"Duplicate found, skipping: {title}")

    conn.commit()
    logging.info(f"OLX scraping complete: {olx_inserted} new properties, {olx_duplicates} duplicates skipped")
    return olx_inserted, olx_duplicates

def scrape_aqarmap(driver, conn, cur):
    """Scrape Aqarmap properties"""
    logging.info("Starting Aqarmap scraping...")
    # First visit main page to establish session
    driver.get("https://aqarmap.com.eg/")
    time.sleep(3)
    logging.info(f"Aqarmap main page: {driver.title}")

    # Navigate to apartment listings
    driver.get("https://aqarmap.com.eg/en/for-sale/property-type/")
    time.sleep(5)
    logging.info(f"Aqarmap apartment page title: {driver.title}")

    # Try different selectors to find listings (updated based on debug results)
    possible_selectors_aq = [
        ".listing-card",  # This worked in our test
        "div[class*='listing']",  # This also worked
        "div[class*='card']",
        ".property-card",
        ".listing-item",
        "[data-testid='property-card']",
        "article"
    ]

    aq_listings = []
    for selector in possible_selectors_aq:
        listings = driver.find_elements(By.CSS_SELECTOR, selector)
        if listings:
            logging.info(f"Found {len(listings)} listings with selector: {selector}")
            aq_listings = listings
            break
        else:
            logging.info(f"No listings found with selector: {selector}")

    logging.info(f"Using {len(aq_listings)} Aqarmap listings")

    aqarmap_inserted = 0
    aqarmap_duplicates = 0
    
    for i, listing in enumerate(aq_listings[:20]):
        # Extract title from the main link - try to get a proper title
        try: 
            # First try to get title from href or title attribute
            title_elem = listing.find_element(By.CSS_SELECTOR, "a.p-2x")
            title = title_elem.get_attribute("title")
            
            # If no title attribute, try to construct from the link text or href
            if not title:
                href = title_elem.get_attribute("href")
                if href and "/property/" in href:
                    # Extract property ID or description from URL
                    title = f"Property {href.split('/')[-1]}"
                else:
                    # Fallback to first line of text
                    title = title_elem.text.split('\n')[0] if title_elem.text else None
                    
            # Clean up the title
            if title and len(title) > 100:
                title = title[:100] + "..."
        except: title=None
        
        # Extract price (first span with price-like text)
        try: 
            price_elem = listing.find_element(By.CSS_SELECTOR, "span.text-title_4")
            raw_price = price_elem.text
            price = normalize_price(raw_price)
            if raw_price != price and price:
                logging.info(f"  Price normalized: '{raw_price}' -> '{price}'")
        except: price=None
        
        # Extract size (look for m²)
        try: 
            size_elem = listing.find_element(By.CSS_SELECTOR, "p.text-caption.text-gray__dark_2")
            size = size_elem.text
        except: size=None
        
        # Extract location
        try: 
            location_elem = listing.find_element(By.CSS_SELECTOR, "p.text-caption.text-gray__dark_2.truncated-text")
            location = location_elem.text
        except: location=None
        
        # Rooms info might be in the title or description
        try: 
            rooms = None
            title_text = title.lower() if title else ""
            # Look for bedroom indicators in title
            if "studio" in title_text:
                rooms = "Studio"
            elif "1 bedroom" in title_text or "1br" in title_text:
                rooms = "1 bedroom"
            elif "2 bedroom" in title_text or "2br" in title_text:
                rooms = "2 bedrooms"
            elif "3 bedroom" in title_text or "3br" in title_text:
                rooms = "3 bedrooms"
            elif "4 bedroom" in title_text or "4br" in title_text:
                rooms = "4 bedrooms"
        except: rooms=None
        
        # Parse bedroom count from rooms text
        beds = parse_bedrooms(rooms)
        
        # Date might not be available on this page
        try: date = None  # Aqarmap doesn't seem to show dates on this page
        except: date=None

        # Get coordinates for the location
        latitude, longitude = get_coordinates(location) if location else (None, None)
        
        logging.info(f"Aqarmap Listing {i+1}: Title={title}, Price={price}, Location={location}, Rooms={rooms}, Beds={beds}, Coords=({latitude}, {longitude})")
        
        # Check for duplicates before inserting
        if not check_duplicate(conn, cur, "aqarmap_properties", title, price, location):
            cur.execute("""
            INSERT INTO aqarmap_properties (title, price, size, location, rooms, beds, date, latitude, longitude)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (title, price, size, location, rooms, beds, date, latitude, longitude))
            aqarmap_inserted += 1
        else:
            aqarmap_duplicates += 1
            logging.info(f"Duplicate found, skipping: {title}")

    conn.commit()
    logging.info(f"Aqarmap scraping complete: {aqarmap_inserted} new properties, {aqarmap_duplicates} duplicates skipped")
    return aqarmap_inserted, aqarmap_duplicates

def main():
    """Main function to run the scraper"""
    # Set up logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Set up database and selenium
    conn, cur = setup_database()
    driver = setup_selenium()
    
    try:
        # Run scrapers
        olx_new, olx_dup = scrape_olx(driver, conn, cur)
        aqarmap_new, aqarmap_dup = scrape_aqarmap(driver, conn, cur)
        
        # Summary
        total_new = olx_new + aqarmap_new
        total_dup = olx_dup + aqarmap_dup
        
        logging.info("=" * 60)
        logging.info("SCRAPING SUMMARY:")
        logging.info(f"OLX: {olx_new} new, {olx_dup} duplicates")
        logging.info(f"Aqarmap: {aqarmap_new} new, {aqarmap_dup} duplicates")
        logging.info(f"TOTAL: {total_new} new properties, {total_dup} duplicates skipped")
        logging.info("=" * 60)
        
    except Exception as e:
        logging.error(f"Scraping failed: {e}")
        raise
    finally:
        # Clean up
        cur.close()
        conn.close()
        driver.quit()

if __name__ == "__main__":
    main()
