from typing import List, Optional
from sqlmodel import Session, select
from datetime import datetime
import uuid

from backend.database.session import engine
from backend.models.task import Task

def add_task(user_id: str, title: str, description: Optional[str] = None, due_date: Optional[datetime] = None) -> Task:
    """Add a new task to the user's list."""
    with Session(engine) as session:
        task = Task(
            user_id=uuid.UUID(user_id) if isinstance(user_id, str) else user_id,
            title=title,
            description=description,
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        session.add(task)
        session.commit()
        session.refresh(task)
        return task

def list_tasks(user_id: str, status: str = "all", limit: int = 100) -> List[Task]:
    """List tasks with optional filters."""
    uid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
    with Session(engine) as session:
        statement = select(Task).where(Task.user_id == uid)
        if status == "pending":
            statement = statement.where(Task.completed == False)
        elif status == "completed":
            statement = statement.where(Task.completed == True)
        
        statement = statement.limit(limit)
        results = session.exec(statement).all()
        return list(results)

def complete_task(user_id: str, task_id: str) -> Optional[Task]:
    """Mark a task as completed."""
    tid = uuid.UUID(task_id) if isinstance(task_id, str) else task_id
    uid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
    with Session(engine) as session:
        task = session.get(Task, tid)
        if not task or str(task.user_id) != str(uid):
            return None
        
        task.completed = True
        task.updated_at = datetime.utcnow()
        session.add(task)
        session.commit()
        session.refresh(task)
        return task

def delete_task(user_id: str, task_id: str) -> bool:
    """Delete a task from the user's list."""
    tid = uuid.UUID(task_id) if isinstance(task_id, str) else task_id
    uid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
    with Session(engine) as session:
        task = session.get(Task, tid)
        if not task or str(task.user_id) != str(uid):
            return False
        
        session.delete(task)
        session.commit()
        return True

def update_task(user_id: str, task_id: str, title: Optional[str] = None, description: Optional[str] = None) -> Optional[Task]:
    """Update an existing task."""
    tid = uuid.UUID(task_id) if isinstance(task_id, str) else task_id
    uid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
    with Session(engine) as session:
        task = session.get(Task, tid)
        if not task or str(task.user_id) != str(uid):
            return None
        
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
            
        task.updated_at = datetime.utcnow()
        session.add(task)
        session.commit()
        session.refresh(task)
        return task
