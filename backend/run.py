"""
Server startup script.

Run this file to start the Stock Screener API server.
Usage: python run.py
"""
import uvicorn

if __name__ == "__main__":
    print("Starting Stock Screener API...")
    print("API docs will be available at: http://localhost:8000/docs")
    print("Press CTRL+C to stop the server")
    print("-" * 50)

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,  # Auto-reload on code changes
    )
