#!/usr/bin/env python3
"""
Daily Real Estate Scraper
Automated script for daily scraping of OLX and Aqarmap properties
"""

import os
import sys
import logging
import traceback
from datetime import datetime
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up logging
def setup_logging():
    """Set up comprehensive logging for the daily scraper"""
    log_dir = project_dir / "logs"
    log_dir.mkdir(exist_ok=True)
    
    # Create log filename with date
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = log_dir / f"scraper_{today}.log"
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)  # Also log to console
        ]
    )
    
    return logging.getLogger(__name__)

def run_daily_scraper():
    """Main function to run the daily scraper with error handling"""
    logger = setup_logging()
    
    logger.info("=" * 60)
    logger.info("STARTING DAILY REAL ESTATE SCRAPER")
    logger.info(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)
    
    try:
        # Import and run the scraper
        from scraper import main as scraper_main
        logger.info("✅ Successfully imported scraper module")
        
        # Run the scraper
        scraper_main()
        
        logger.info("✅ Daily scraping completed successfully!")
        logger.info("=" * 60)
        return True
        
    except ImportError as e:
        logger.error(f"❌ Failed to import scraper module: {e}")
        logger.error("Make sure scraper.py is in the same directory")
        return False
        
    except Exception as e:
        logger.error(f"❌ Scraper failed with error: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error(f"Traceback:\n{traceback.format_exc()}")
        return False

if __name__ == "__main__":
    success = run_daily_scraper()
    sys.exit(0 if success else 1)
