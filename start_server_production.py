#!/usr/bin/env python3
"""
Restaurant Management System Production Server Startup Script
"""

import uvicorn
import sys
import os
from init_db import init_production_db

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("🚀 Starting Restaurant Management System (Production)...")
    print("📖 API Documentation: /docs")
    print("🌐 Frontend Application: /app")
    print("📊 Alternative API docs: /redoc")
    print("-" * 50)
    
    # Initialize database with sample data
    init_production_db()
    
    # Get port from environment variable or default to 8000
    port = int(os.environ.get("PORT", 8000))
    
    try:
        uvicorn.run(
            "api.main:app",
            host="0.0.0.0",  # Listen on all interfaces for production
            port=port, 
            reload=False,  # Disable reload in production
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped gracefully!")
