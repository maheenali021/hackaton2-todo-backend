import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.auth import router as auth_router
from api.tasks import router as tasks_router
from api.chat_endpoint import router as chat_router
from init_db import create_db_and_tables
from dotenv import load_dotenv
import uvicorn
from threading import Thread

# Load environment variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Initializing database...")
    create_db_and_tables()
    yield
    # Shutdown

app = FastAPI(
    title="Todo Web Application API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/api/v1")
app.include_router(tasks_router, prefix="/api/v1/users/{user_id}")
app.include_router(chat_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"message": "Todo Web Application API", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

# For Hugging Face Spaces compatibility
def start_server():
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 7860)))

if __name__ == "__main__":
    start_server()