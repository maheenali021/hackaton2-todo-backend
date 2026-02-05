import sys
import os
from datetime import datetime
from typing import Optional

# Add the parent directory to sys.path to allow importing from database and models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server.fastmcp import FastMCP
from backend.todo_mcp.todo_tools import add_task, list_tasks, complete_task, delete_task, update_task

# Initialize FastMCP server
mcp = FastMCP("Todo Task Manager")

@mcp.tool()
def api_add_task(user_id: str, title: str, description: Optional[str] = None) -> str:
    """
    Add a new task for a specific user.
    
    Args:
        user_id: The ID of the user creating the task.
        title: The title of the task.
        description: Optional description of the task.
    """
    try:
        task = add_task(user_id, title, description)
        return f"Task created successfully: '{task.title}' (ID: {task.id})"
    except Exception as e:
        return f"Error creating task: {str(e)}"

@mcp.tool()
def api_list_tasks(user_id: str, status: str = "all") -> str:
    """
    List tasks for a specific user.
    
    Args:
        user_id: The ID of the user.
        status: Filter by status ('all', 'pending', 'completed'). Defaults to 'all'.
    """
    try:
        tasks = list_tasks(user_id, status)
        if not tasks:
            return f"No {status} tasks found for user."
        
        result = [f"Found {len(tasks)} tasks:"]
        for t in tasks:
            status_str = "✅" if t.completed else "⏳"
            result.append(f"{status_str} [ID: {t.id}] {t.title}")
        
        return "\n".join(result)
    except Exception as e:
        return f"Error listing tasks: {str(e)}"

@mcp.tool()
def api_complete_task(user_id: str, task_id: str) -> str:
    """
    Mark a task as completed for a user.
    
    Args:
        user_id: The ID of the user.
        task_id: The ID of the task to complete.
    """
    try:
        task = complete_task(user_id, task_id)
        if task:
            return f"Task '{task.title}' marked as completed."
        return f"Task with ID {task_id} not found or doesn't belong to you."
    except Exception as e:
        return f"Error completing task: {str(e)}"

@mcp.tool()
def api_delete_task(user_id: str, task_id: str) -> str:
    """
    Delete a task for a user.
    
    Args:
        user_id: The ID of the user.
        task_id: The ID of the task to delete.
    """
    try:
        success = delete_task(user_id, task_id)
        if success:
            return f"Task with ID {task_id} deleted successfully."
        return f"Task with ID {task_id} not found or doesn't belong to you."
    except Exception as e:
        return f"Error deleting task: {str(e)}"

@mcp.tool()
def api_update_task(user_id: str, task_id: str, title: Optional[str] = None, description: Optional[str] = None) -> str:
    """
    Update an existing task's title or description.
    
    Args:
        user_id: The ID of the user.
        task_id: The ID of the task to update.
        title: New title (optional).
        description: New description (optional).
    """
    try:
        task = update_task(user_id, task_id, title, description)
        if task:
            return f"Task with ID {task_id} updated successfully."
        return f"Task with ID {task_id} not found or doesn't belong to you."
    except Exception as e:
        return f"Error updating task: {str(e)}"

if __name__ == "__main__":
    # In a real scenario, this would start the MCP server
    # For stdio, we just run it
    mcp.run()
