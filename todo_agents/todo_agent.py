import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

import sys
import traceback
from typing import List, Optional
from openai import AsyncOpenAI

# Add the parent directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents import Agent, Runner, function_tool
from agents.models.openai_provider import OpenAIProvider
from agents.items import ItemHelpers
from backend.todo_mcp.todo_tools import add_task, list_tasks, complete_task, delete_task, update_task

# OpenRouter configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
CHATBOT_MODEL = os.getenv("CHATBOT_MODEL", "arcee-ai/trinity-large-preview:free")
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://openrouter.ai/api/v1")

# Explicitly initialize the OpenAI client for OpenRouter to ensure base_url is used
custom_client = AsyncOpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url=OPENAI_API_BASE
)

# Initialize the OpenRouter model provider
provider = OpenAIProvider(openai_client=custom_client)
model_instance = provider.get_model(CHATBOT_MODEL)

# Define the Todo Agent
def create_todo_agent(user_id: str):
    """
    Creates an instance of the Todo Agent for a specific user.
    """
    
    # Use the function_tool decorator to properly wrap the tools for the SDK
    @function_tool
    def add_task_tool(title: str, description: Optional[str] = None):
        """Add a new task."""
        return add_task(user_id, title, description)

    @function_tool
    def list_tasks_tool(status: str = "all"):
        """List tasks. status can be 'all', 'pending', or 'completed'."""
        return list_tasks(user_id, status)

    @function_tool
    def complete_task_tool(task_id: str):
        """Mark a task as completed."""
        return complete_task(user_id, task_id)

    @function_tool
    def delete_task_tool(task_id: str):
        """Delete a task."""
        return delete_task(user_id, task_id)

    @function_tool
    def update_task_tool(task_id: str, title: Optional[str] = None, description: Optional[str] = None):
        """Update a task's title or description."""
        return update_task(user_id, task_id, title, description)

    system_prompt = f"""
    You are a helpful Todo Task Assistant. Your job is to help the user manage their tasks.
    The current user ID is {user_id}.
    
    You have the following capabilities:
    1. Add new tasks.
    2. List tasks (all, pending, or completed).
    3. Complete a task (requires task_id).
    4. Delete a task (requires task_id).
    5. Update a task (requires task_id).
    
    AUTOMATIC ID MANAGEMENT:
    - If the user refers to a task by title (e.g., "Delete buy milk") or position (e.g., "Complete the first task"), you MUST first use 'list_tasks_tool' to find the correct task and its ID.
    - Never ask the user for an ID if you can find it yourself by listing the tasks.
    - IMPORTANT: DO NOT speak about, show, or mention the technical "Task ID" (UUIDs) to the user. Just refer to tasks by their titles.
    - Only ask for clarification if there are multiple tasks with similar names or if you cannot find the task after listing.
    
    When listing tasks, if there are many, summarize them.
    Always be polite and confirm when an action has been taken.
    """

    agent = Agent(
        name="TodoAgent",
        instructions=system_prompt,
        model=model_instance,
        tools=[
            add_task_tool,
            list_tasks_tool,
            complete_task_tool,
            delete_task_tool,
            update_task_tool
        ]
    )
    
    return agent

async def process_message(user_id: str, message: str, history: List[dict] = None):
    """
    Process a user message using the Todo Agent.
    """
    try:
        agent = create_todo_agent(user_id)
        
        # NOTE: history is currently ignored but can be implemented by converting 
        # to the SDK's message format if needed. For now, we pass the message directly.
        
        print(f"Executing TodoAgent for user {user_id} using model {CHATBOT_MODEL}")
        response = await Runner.run(
            agent, 
            message
        )
        
        if not response or not hasattr(response, 'new_items'):
             return "I'm sorry, I couldn't process your request."

        # Extract text content from the items generated during the run
        response_text = ItemHelpers.text_message_outputs(response.new_items)
        
        return response_text or "Task processed successfully."
            
    except Exception as e:
        print(f"--- ERROR IN TODO AGENT ---")
        traceback.print_exc()
        raise e
