# Database Server Check Guide

## Quick Check Methods

### Method 1: Use the Check Script (Recommended)
```bash
cd /Users/malakabdelhamid/Desktop/InvestmentProject
source venv/bin/activate
python3 check_database.py
```

### Method 2: Manual Commands

#### Check if PostgreSQL is Running

**Option A: Using pg_isready (if installed)**
```bash
pg_isready -h localhost -p 5432
```
- If it says "accepting connections" → ✅ PostgreSQL is running
- If it says "no response" → ❌ PostgreSQL is not running

**Option B: Check Homebrew Services**
```bash
brew services list | grep postgresql
```
- Look for `postgresql` or `postgresql@14` (or your version)
- Status should be `started` (green) not `stopped` (red)

**Option C: Check Running Processes**
```bash
ps aux | grep postgres | grep -v grep
```
- If you see postgres processes → ✅ PostgreSQL is running
- If nothing → ❌ PostgreSQL is not running

#### Start PostgreSQL

**If installed via Homebrew:**
```bash
# Start PostgreSQL (replace @14 with your version if different)
brew services start postgresql@14

# Or for older versions
brew services start postgresql
```

**If installed via PostgreSQL.app or installer:**
```bash
# Find your data directory first
pg_config --sharedir

# Then start it
pg_ctl -D /usr/local/var/postgres start

# Or if data is in a different location
pg_ctl -D /Library/PostgreSQL/14/data start
```

**Check which version you have:**
```bash
psql --version
# or
postgres --version
```

#### Test Database Connection

**Using psql command line:**
```bash
psql -U malak.abdelhamid -d real_estate -h localhost -p 5432
```

**Using Python:**
```bash
cd /Users/malakabdelhamid/Desktop/InvestmentProject
source venv/bin/activate
python3 -c "import psycopg2; conn = psycopg2.connect('postgresql://malak.abdelhamid@localhost:5432/real_estate'); print('✅ Connected!'); conn.close()"
```

#### Check Database Health via API

Once your backend is running:
```bash
curl http://localhost:8001/health/db
```

This will show:
- Database connection status
- Number of users in the database

## Common Issues

### Issue: "Connection refused"
**Solution:** PostgreSQL is not running. Start it using one of the methods above.

### Issue: "Database does not exist"
**Solution:** Create the database:
```bash
createdb -U malak.abdelhamid real_estate
```

### Issue: "Authentication failed"
**Solution:** Check your database user and password. The connection string in your config might need a password:
```bash
# Check your .env file or config.py
# Update DB_URL if needed
```

### Issue: "Connection timeout"
**Solution:** 
1. Make sure PostgreSQL is running
2. Check firewall settings
3. Verify the port (default is 5432)
4. Check if PostgreSQL is listening on the correct interface:
   ```bash
   lsof -i :5432
   ```

## Auto-start PostgreSQL on Boot

**Using Homebrew:**
```bash
brew services start postgresql@14
# This will start PostgreSQL automatically on system boot
```

**Check current status:**
```bash
brew services list
```

## Verify Database Tables

Once connected, verify your users table exists:
```bash
psql -U malak.abdelhamid -d real_estate -c "\dt"
# Should show 'users' table in the list
```

Check if users exist:
```bash
psql -U malak.abdelhamid -d real_estate -c "SELECT COUNT(*) FROM users;"
```




