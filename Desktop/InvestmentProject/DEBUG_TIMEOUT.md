# Debugging Login Timeout Issue

## Where the Issue Most Likely Is

Based on the code structure, the timeout could be happening at these points (in order of likelihood):

### 1. **Database Query (Most Likely)**
- **Location**: `get_user_by_email()` in `backend/app/utils/user_utils.py`
- **Why**: Even with optimization, database queries can hang if:
  - Connection pool is exhausted
  - Database has locks
  - Network issues between app and database
  - Missing index on email column

### 2. **Database Connection Pool**
- **Location**: `backend/app/database.py` - SQLAlchemy connection pool
- **Why**: If all connections are checked out, new requests wait indefinitely
- **Check**: Pool size might be too small or connections not being released

### 3. **Password Verification**
- **Location**: `verify_password()` in `backend/app/utils/auth_utils.py`
- **Why**: bcrypt is CPU-intensive, but shouldn't take 30+ seconds
- **Less likely**: Only if password is extremely long or bcrypt is misconfigured

### 4. **Async/Sync Mismatch**
- **Location**: Login endpoint is `async` but uses sync database operations
- **Why**: FastAPI might be blocking on sync operations
- **Solution**: Could use `run_in_threadpool` for database operations

### 5. **Response Building**
- **Location**: Building `TokenResponse` and `UserResponse` objects
- **Why**: Accessing user attributes might trigger lazy loading
- **Less likely**: But possible if relationships are being loaded

## How to Find the Issue

### Step 1: Run the Test Script

```bash
cd /Users/malakabdelhamid/Desktop/InvestmentProject
source venv/bin/activate
python3 test_login.py your-email@example.com your-password
```

This will test each component separately and show timing for:
- Database connection
- User query
- Password verification
- Direct SQL query (bypassing ORM)

**Look for**: Any step taking > 1 second indicates the bottleneck.

### Step 2: Check Backend Logs

When you try to login, watch the backend terminal. You should now see detailed timing logs like:

```
[LOGIN] Started at 0.000s - Email: user@example.com
[LOGIN] User query took 0.123s (total: 0.125s)
[LOGIN] Password verification took 0.045s (total: 0.170s)
[LOGIN] Token creation took 0.001s (total: 0.171s)
[LOGIN] ✅ Login completed successfully in 0.172s total
```

**If you see**:
- `User query took X.XXXs` where X > 1 → Database query is slow
- `Password verification took X.XXXs` where X > 1 → Password hashing issue
- Logs stop at a certain point → That's where it's hanging

### Step 3: Check Browser Network Tab

1. Open browser DevTools (F12)
2. Go to Network tab
3. Try to login
4. Look at the `/auth/login` request:
   - **Status**: Should be 200 (success) or 401/500 (error)
   - **Time**: How long it took
   - **Response**: What was returned

**If you see**:
- Request pending for 30s then timeout → Backend is hanging
- Request fails immediately → Network/connection issue
- Request succeeds but takes > 5s → Backend is slow

### Step 4: Test Database Directly

```bash
# Test if you can query the user directly
psql -U malak.abdelhamid -d real_estate -c "SELECT id, email FROM users WHERE email = 'your-email@example.com';"
```

If this is fast but login times out, the issue is in the application layer, not the database.

### Step 5: Check Connection Pool Status

Add this to your backend temporarily to check pool status:

```python
# In backend/app/routes/auth.py, add at the start of login function:
from app.database import engine
pool = engine.pool
print(f"[POOL] Size: {pool.size()}, Checked out: {pool.checkedout()}, Overflow: {pool.overflow()}")
```

If `checkedout` equals `size` and `overflow` is high, the pool is exhausted.

## Quick Fixes to Try

### Fix 1: Increase Connection Pool Size

In `backend/app/database.py`:
```python
engine = create_engine(
    DB_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=10,  # Increase from 5
    max_overflow=20,  # Increase from 10
    ...
)
```

### Fix 2: Use Thread Pool for Database Operations

In `backend/app/routes/auth.py`:
```python
from fastapi.concurrency import run_in_threadpool

# In login function:
user = await run_in_threadpool(get_user_by_email, db, normalized_email)
```

### Fix 3: Add Query Timeout

In `backend/app/database.py`:
```python
connect_args = {
    "connect_timeout": 5,
    "options": "-c statement_timeout=5000"  # 5 second query timeout
}
```

### Fix 4: Check for Database Locks

```bash
# Check for active queries/locks
psql -U malak.abdelhamid -d real_estate -c "SELECT * FROM pg_stat_activity WHERE state = 'active';"
```

## Most Likely Solution

Based on the symptoms (timeout with existing user), the issue is most likely:

1. **Connection pool exhaustion** - Previous requests didn't release connections
2. **Database query hanging** - Missing index or slow query
3. **Async blocking** - Sync database operations blocking the event loop

**Try this first**: Restart your backend server to clear the connection pool, then try logging in again. If it works after restart, it's a connection pool issue.

## Next Steps

1. Run `test_login.py` to see which component is slow
2. Check backend logs for timing information
3. Try the quick fixes above
4. Share the results and we can pinpoint the exact issue




