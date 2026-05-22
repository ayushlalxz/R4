"""
Entry point — run from project root:
    python run.py
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import app
from database.db import init_db

if __name__ == '__main__':
    init_db()
    print("\n=== R4 Natural Products Store ===")
    print("   Visit: http://localhost:5000\n")
    app.run(debug=True, port=5000)
