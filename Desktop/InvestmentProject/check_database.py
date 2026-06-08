#!/usr/bin/env python3
"""
Script to check if PostgreSQL database is running and accessible.
"""
import sys
import os
from pathlib import Path

# Add backend to path
project_root = Path(__file__).parent
backend_dir = project_root / "backend"
sys.path.insert(0, str(backend_dir))
sys.path.insert(0, str(project_root))

import subprocess
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get DB_URL from environment or use default
DB_URL = os.getenv("DB_URL", "postgresql://malak.abdelhamid@localhost:5432/real_estate")

def check_postgresql_service():
    """Check if PostgreSQL service is running."""
    print("🔍 Checking if PostgreSQL service is running...")
    
    # Try different methods to check PostgreSQL status
    methods = [
        # Homebrew PostgreSQL
        ["brew", "services", "list"],
        # System service (if installed via installer)
        ["pg_isready", "-h", "localhost", "-p", "5432"],
        # Check for postgres process
        ["ps aux | grep -i postgres | grep -v grep"],
    ]
    
    # Check if pg_isready is available
    try:
        result = subprocess.run(
            ["pg_isready", "-h", "localhost", "-p", "5432"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("✅ PostgreSQL service is running!")
            print(f"   {result.stdout.strip()}")
            return True
        else:
            print("❌ PostgreSQL service is not responding")
            print(f"   {result.stderr.strip()}")
            return False
    except FileNotFoundError:
        print("⚠️  pg_isready command not found")
    except subprocess.TimeoutExpired:
        print("❌ PostgreSQL check timed out")
        return False
    except Exception as e:
        print(f"⚠️  Error checking PostgreSQL: {e}")
    
    # Check for running postgres processes
    try:
        result = subprocess.run(
            ["ps", "aux"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if "postgres" in result.stdout.lower():
            print("✅ PostgreSQL process detected")
            return True
    except Exception as e:
        print(f"⚠️  Could not check processes: {e}")
    
    return None

def test_database_connection():
    """Test database connection using the configured DB_URL."""
    print("\n🔍 Testing database connection...")
    print(f"   Connection string: {DB_URL.split('@')[0]}@...")
    
    try:
        # Parse connection string
        # Format: postgresql://user@host:port/database
        if "postgresql://" in DB_URL or "postgres://" in DB_URL:
            # Extract components
            conn_str = DB_URL.replace("postgresql://", "").replace("postgres://", "")
            if "@" in conn_str:
                user_part, rest = conn_str.split("@", 1)
                if ":" in rest:
                    host_part, db_part = rest.split("/", 1)
                    if ":" in host_part:
                        host, port = host_part.split(":")
                    else:
                        host = host_part
                        port = "5432"
                    db_name = db_part.split("?")[0]  # Remove query params
                    user = user_part
                else:
                    print("❌ Invalid connection string format")
                    return False
            else:
                print("❌ Could not parse connection string")
                return False
            
            print(f"   Host: {host}")
            print(f"   Port: {port}")
            print(f"   Database: {db_name}")
            print(f"   User: {user}")
            
            # Try to connect
            conn = psycopg2.connect(
                host=host,
                port=port,
                database=db_name,
                user=user,
                connect_timeout=5
            )
            print("✅ Database connection successful!")
            
            # Test a simple query
            cur = conn.cursor()
            cur.execute("SELECT version();")
            version = cur.fetchone()[0]
            print(f"   PostgreSQL version: {version.split(',')[0]}")
            
            # Check if users table exists
            cur.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'users'
                );
            """)
            users_table_exists = cur.fetchone()[0]
            
            if users_table_exists:
                cur.execute("SELECT COUNT(*) FROM users;")
                user_count = cur.fetchone()[0]
                print(f"✅ Users table exists with {user_count} users")
            else:
                print("⚠️  Users table does not exist")
            
            cur.close()
            conn.close()
            return True
            
    except psycopg2.OperationalError as e:
        print(f"❌ Database connection failed: {e}")
        print("\n💡 Troubleshooting tips:")
        print("   1. Make sure PostgreSQL is running:")
        print("      brew services start postgresql@14  # or your version")
        print("   2. Check if the database exists:")
        print("      psql -U malak.abdelhamid -d real_estate")
        print("   3. Verify connection settings in .env or config.py")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {type(e).__name__}: {e}")
        return False

def main():
    print("=" * 60)
    print("PostgreSQL Database Health Check")
    print("=" * 60)
    
    # Check if service is running
    service_status = check_postgresql_service()
    
    if service_status is False:
        print("\n💡 To start PostgreSQL:")
        print("   brew services start postgresql@14  # or your version")
        print("   # OR")
        print("   pg_ctl -D /usr/local/var/postgres start")
        print("\n   Then run this script again.")
        sys.exit(1)
    
    # Test connection
    connection_ok = test_database_connection()
    
    print("\n" + "=" * 60)
    if connection_ok:
        print("✅ All checks passed! Database is ready.")
        sys.exit(0)
    else:
        print("❌ Database connection failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()

