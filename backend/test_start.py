import sys
import traceback

print("Python version:", sys.version, flush=True)
print("Python executable:", sys.executable, flush=True)

try:
    print("Importing Flask...", flush=True)
    import flask
    print("Flask version:", flask.__version__, flush=True)
    
    print("Importing other packages...", flush=True)
    import flask_cors
    import flask_jwt_extended
    import flask_bcrypt
    import pymysql
    print("All imports OK", flush=True)
    
    print("Testing MySQL connection...", flush=True)
    from dotenv import load_dotenv
    import os
    load_dotenv()
    
    conn = pymysql.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', 'Yogesh@2003'),
        port=int(os.getenv('DB_PORT', 3306)),
        connect_timeout=5
    )
    print("MySQL connected OK!", flush=True)
    conn.close()
    
    print("Trying to start app...", flush=True)
    from app import app
    print("App imported successfully!", flush=True)
    
    print("Starting server on port 5000...", flush=True)
    app.run(host="0.0.0.0", port=5000, debug=False)
    
except Exception as e:
    print(f"ERROR: {e}", flush=True)
    traceback.print_exc()
    sys.exit(1)
