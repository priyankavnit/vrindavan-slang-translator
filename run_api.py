#!/usr/bin/env python3
"""
Simple startup script for the Brij Language Translator API.
"""

import uvicorn
import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

if __name__ == "__main__":
    print("🚀 Starting Brij Language Translator API...")
    print("📍 API will be available at: http://localhost:8001")
    print("🌐 Web interface will be available at: http://localhost:8001")
    print("📚 API documentation will be available at: http://localhost:8001/docs")
    print("\nPress Ctrl+C to stop the server")
    
    uvicorn.run(
        "brij_translator.api.main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )