#!/bin/bash

# Setup script for daily real estate scraping with cron

echo "🚀 Setting up daily real estate scraper with cron..."

# Get the project directory
PROJECT_DIR="/Users/malakabdelhamid/Desktop/InvestmentProject"

# Make the daily scraper executable
chmod +x "$PROJECT_DIR/daily_scraper.py"

# Create logs directory
mkdir -p "$PROJECT_DIR/logs"

# Create a cron job that runs daily at 8 AM
CRON_JOB="0 8 * * * cd $PROJECT_DIR && source venv/bin/activate && python3 daily_scraper.py >> logs/cron.log 2>&1"

# Add the cron job (this will add it to the current user's crontab)
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✅ Cron job added successfully!"
echo "📅 The scraper will run daily at 8:00 AM"
echo "📁 Logs will be saved in: $PROJECT_DIR/logs/"
echo ""
echo "To view current cron jobs, run: crontab -l"
echo "To remove the cron job, run: crontab -e (then delete the line)"
echo ""
echo "🧪 Testing the scraper..."
cd "$PROJECT_DIR"
source venv/bin/activate
python3 daily_scraper.py

