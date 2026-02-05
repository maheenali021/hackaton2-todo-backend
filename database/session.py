from sqlmodel import create_engine, Session
from typing import Generator
import os

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

# Use absolute path to ensure the database file is found regardless of working directory
db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "todo_app.db")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{db_path}")

# For SQLite, we need to add check_same_thread=False
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, echo=True, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL, echo=True)

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session