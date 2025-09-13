#!/usr/bin/env python3
"""
Restaurant Management System Server Startup Script
"""

import uvicorn
import sys
import os

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("🚀 Starting Restaurant Management System...")
    print("📖 API Documentation: http://localhost:8000/docs")
    print("🌐 Frontend Application: http://localhost:8000/app")
    print("📊 Alternative API docs: http://localhost:8000/redoc")
    print("⏹️  Press CTRL+C to stop the server")
    print("-" * 50)
    
    try:
        uvicorn.run(
            "api.main:app",
            host="localhost", 
            port=8000, 
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped gracefully!")
