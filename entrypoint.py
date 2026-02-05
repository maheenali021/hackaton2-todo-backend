#!/usr/bin/env python
"""
Entrypoint for Hugging Face Spaces
"""
import os
import subprocess
import sys

def main():
    # Set default port if not provided by Hugging Face
    port = os.environ.get("PORT", "7860")

    # Initialize database
    print("Initializing database...")
    subprocess.run([sys.executable, "backend/init_db.py"])

    # Start the server
    cmd = [
        "uvicorn",
        "backend.app:app",
        "--host", "0.0.0.0",
        "--port", port,
        "--reload" if os.environ.get("DEBUG", "false").lower() == "true" else ""
    ]

    # Remove empty string arguments
    cmd = [arg for arg in cmd if arg]

    print(f"Starting server on port {port}...")
    os.execvp("uvicorn", cmd)

if __name__ == "__main__":
    main()