import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlmodel import SQLModel
from sqlalchemy import create_engine as sa_create_engine
from dotenv import load_dotenv
from models.user import User
from models.task import Task
from models.conversation import Conversation
from models.message import Message

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

# Get the database URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./todo_app.db")

print(f"Connecting to database: {DATABASE_URL[:50]}...")

# For SQLite, we need to add check_same_thread=False
if DATABASE_URL.startswith("sqlite"):
    engine = sa_create_engine(DATABASE_URL, echo=True, connect_args={"check_same_thread": False})
else:
    engine = sa_create_engine(DATABASE_URL, echo=True)

def create_db_and_tables():
    print("Creating database tables...")
    SQLModel.metadata.create_all(engine)
    print("✓ Database tables created successfully!")

if __name__ == "__main__":
    create_db_and_tables()