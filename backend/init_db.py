import psycopg2
import os
from dotenv import load_dotenv

# Load env file
load_dotenv()

db_user = os.getenv("DB_USER", "postgres")
db_pass = os.getenv("DB_PASSWORD", "")
db_host = os.getenv("DB_HOST", "127.0.0.1")
db_port = int(os.getenv("DB_PORT", "5432"))
db_name = os.getenv("DB_NAME", "timesheet_new")

print(f"Connecting to PostgreSQL server to verify/create database '{db_name}'...")
try:
    # Connect to the default 'postgres' database to create/recreate our database
    conn = psycopg2.connect(
        host=db_host,
        user=db_user,
        password=db_pass,
        port=db_port,
        dbname="postgres"
    )
    conn.autocommit = True  # Required for CREATE/DROP DATABASE commands
    cursor = conn.cursor()

    # Terminate any active connections to the target database before dropping
    cursor.execute(f"""
        SELECT pg_terminate_backend(pid)
        FROM pg_stat_activity
        WHERE datname = '{db_name}' AND pid <> pg_backend_pid();
    """)
    cursor.execute(f"DROP DATABASE IF EXISTS {db_name}")
    cursor.execute(f"CREATE DATABASE {db_name}")
    print(f"✅ Database '{db_name}' recreated fresh.")
    conn.close()
except Exception as e:
    print(f"❌ Failed to connect/create database: {e}")
    exit(1)

# Now import app and run SQLAlchemy migrations
try:
    from app import app, db
    from database.seed_data import seed
    with app.app_context():
        print("Creating all tables via SQLAlchemy...")
        db.create_all()
        print("✅ Tables created.")
        print("Seeding database...")
        seed()
        print("✅ Database successfully initialized and seeded!")
except Exception as e:
    print(f"❌ Error during SQLAlchemy setup/seeding: {e}")
