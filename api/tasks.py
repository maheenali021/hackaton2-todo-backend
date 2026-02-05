from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from uuid import UUID
from backend.database.session import get_session
from backend.models.task import Task, TaskCreate, TaskUpdate
from backend.schemas.task import TaskCreate as TaskCreateSchema, TaskUpdate as TaskUpdateSchema, TaskResponse
from backend.utils.auth import verify_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Security

router = APIRouter(prefix="/tasks", tags=["tasks"])
security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)):
    token = credentials.credentials
    token_data = verify_token(token)
    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token_data

@router.get("/", response_model=List[TaskResponse])
def get_tasks(
    user_id: UUID,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Verify that the user_id in the URL matches the user_id in the token
    if str(current_user.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access these tasks"
        )

    # Get all tasks for the user
    tasks = session.exec(select(Task).where(Task.user_id == user_id)).all()
    return [TaskResponse.from_orm(task) if hasattr(task, '__dict__') else TaskResponse.model_validate(task) for task in tasks]


@router.post("/", response_model=TaskResponse)
def create_task(
    user_id: UUID,
    task: TaskCreateSchema,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Verify that the user_id in the URL matches the user_id in the token
    if str(current_user.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create tasks for this user"
        )

    # Validate that title is not empty
    if not task.title.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task title cannot be empty"
        )

    # Create the task
    db_task = Task(
        title=task.title,
        description=task.description,
        completed=False,
        user_id=user_id
    )
    session.add(db_task)
    session.commit()
    session.refresh(db_task)

    return TaskResponse.model_validate(db_task)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    user_id: UUID,
    task_id: UUID,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Verify that the user_id in the URL matches the user_id in the token
    if str(current_user.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this task"
        )

    # Get the specific task
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Verify that the task belongs to the user
    if str(task.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this task"
        )

    return TaskResponse.model_validate(task)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    user_id: UUID,
    task_id: UUID,
    task_update: TaskUpdateSchema,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Verify that the user_id in the URL matches the user_id in the token
    if str(current_user.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this task"
        )

    # Get the task
    db_task = session.get(Task, task_id)
    if not db_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Verify that the task belongs to the user
    if str(db_task.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this task"
        )

    # Update the task fields if they are provided
    if task_update.title is not None:
        if not task_update.title.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Task title cannot be empty"
            )
        db_task.title = task_update.title
    if task_update.description is not None:
        db_task.description = task_update.description
    if task_update.completed is not None:
        db_task.completed = task_update.completed

    session.add(db_task)
    session.commit()
    session.refresh(db_task)

    return TaskResponse.model_validate(db_task)


@router.delete("/{task_id}")
def delete_task(
    user_id: UUID,
    task_id: UUID,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Verify that the user_id in the URL matches the user_id in the token
    if str(current_user.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this task"
        )

    # Get the task
    db_task = session.get(Task, task_id)
    if not db_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Verify that the task belongs to the user
    if str(db_task.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this task"
        )

    session.delete(db_task)
    session.commit()

    return {"message": "Task deleted successfully"}


@router.patch("/{task_id}/complete")
def toggle_task_completion(
    user_id: UUID,
    task_id: UUID,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Verify that the user_id in the URL matches the user_id in the token
    if str(current_user.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this task"
        )

    # Get the task
    db_task = session.get(Task, task_id)
    if not db_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Verify that the task belongs to the user
    if str(db_task.user_id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this task"
        )

    # Toggle the completion status
    db_task.completed = not db_task.completed
    session.add(db_task)
    session.commit()
    session.refresh(db_task)

    return {"completed": db_task.completed}