#!/usr/bin/env python3
"""
Test script to debug login timeout issues.
This script tests each component of the login process separately.
"""
import sys
import time
from pathlib import Path

# Add backend to path
project_root = Path(__file__).parent
backend_dir = project_root / "backend"
sys.path.insert(0, str(backend_dir))
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from app.database import get_db, engine
from app.utils.user_utils import get_user_by_email
from app.utils.auth_utils import verify_password
from app.models.user import User

def test_database_connection():
    """Test 1: Basic database connection"""
    print("=" * 60)
    print("TEST 1: Database Connection")
    print("=" * 60)
    start = time.time()
    try:
        db = next(get_db())
        elapsed = time.time() - start
        print(f"✅ Database connection: {elapsed:.3f}s")
        
        # Test simple query
        from sqlalchemy import text
        start = time.time()
        result = db.execute(text("SELECT 1")).scalar()
        elapsed = time.time() - start
        print(f"✅ Simple query: {elapsed:.3f}s")
        
        db.close()
        return True
    except Exception as e:
        elapsed = time.time() - start
        print(f"❌ Database connection failed ({elapsed:.3f}s): {e}")
        return False

def test_user_query(email):
    """Test 2: User lookup query"""
    print("\n" + "=" * 60)
    print("TEST 2: User Lookup Query")
    print("=" * 60)
    start = time.time()
    try:
        db = next(get_db())
        elapsed = time.time() - start
        print(f"✅ Got database session: {elapsed:.3f}s")
        
        start = time.time()
        user = get_user_by_email(db, email)
        elapsed = time.time() - start
        print(f"✅ User query: {elapsed:.3f}s")
        
        if user:
            print(f"   Found user: {user.id} - {user.email}")
        else:
            print(f"   ❌ User not found")
        
        db.close()
        return user
    except Exception as e:
        elapsed = time.time() - start
        print(f"❌ User query failed ({elapsed:.3f}s): {e}")
        import traceback
        traceback.print_exc()
        return None

def test_password_verification(user, password):
    """Test 3: Password verification"""
    print("\n" + "=" * 60)
    print("TEST 3: Password Verification")
    print("=" * 60)
    if not user:
        print("❌ Cannot test password - user not found")
        return False
    
    start = time.time()
    try:
        result = verify_password(password, user.hashed_password)
        elapsed = time.time() - start
        print(f"✅ Password verification: {elapsed:.3f}s")
        print(f"   Result: {result}")
        return result
    except Exception as e:
        elapsed = time.time() - start
        print(f"❌ Password verification failed ({elapsed:.3f}s): {e}")
        import traceback
        traceback.print_exc()
        return False

def test_direct_sql_query(email):
    """Test 4: Direct SQL query (bypassing ORM)"""
    print("\n" + "=" * 60)
    print("TEST 4: Direct SQL Query (Bypassing ORM)")
    print("=" * 60)
    start = time.time()
    try:
        from sqlalchemy import text
        db = next(get_db())
        elapsed = time.time() - start
        print(f"✅ Got database session: {elapsed:.3f}s")
        
        start = time.time()
        result = db.execute(
            text("SELECT id, email, hashed_password FROM users WHERE email = :email LIMIT 1"),
            {"email": email.lower().strip()}
        ).fetchone()
        elapsed = time.time() - start
        print(f"✅ Direct SQL query: {elapsed:.3f}s")
        
        if result:
            print(f"   Found user: {result[0]} - {result[1]}")
        else:
            print(f"   ❌ User not found")
        
        db.close()
        return result
    except Exception as e:
        elapsed = time.time() - start
        print(f"❌ Direct SQL query failed ({elapsed:.3f}s): {e}")
        import traceback
        traceback.print_exc()
        return None

def test_connection_pool():
    """Test 5: Connection pool status"""
    print("\n" + "=" * 60)
    print("TEST 5: Connection Pool Status")
    print("=" * 60)
    try:
        pool = engine.pool
        print(f"Pool size: {pool.size()}")
        print(f"Checked out: {pool.checkedout()}")
        print(f"Checked in: {pool.checkedin()}")
        print(f"Overflow: {pool.overflow()}")
        print(f"Status: {'✅ Healthy' if pool.size() > 0 else '⚠️ Empty'}")
        return True
    except Exception as e:
        print(f"❌ Could not check pool status: {e}")
        return False

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 test_login.py <email> <password>")
        print("Example: python3 test_login.py user@example.com mypassword")
        sys.exit(1)
    
    email = sys.argv[1]
    password = sys.argv[2]
    
    print("\n" + "=" * 60)
    print("LOGIN DEBUGGING TEST SUITE")
    print("=" * 60)
    print(f"Testing login for: {email}")
    print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run all tests
    if not test_database_connection():
        print("\n❌ Database connection failed. Cannot continue.")
        sys.exit(1)
    
    test_connection_pool()
    
    user = test_user_query(email)
    
    if user:
        test_password_verification(user, password)
    
    # Try direct SQL as comparison
    test_direct_sql_query(email)
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print("If any test took > 1 second, that's likely the bottleneck.")
    print("If all tests are fast but login still times out, check:")
    print("  1. Backend server logs")
    print("  2. Network/firewall issues")
    print("  3. Frontend timeout settings")

if __name__ == "__main__":
    main()

