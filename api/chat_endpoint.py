from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List, Optional
import uuid
from datetime import datetime

from backend.database.session import engine
from backend.models.conversation import Conversation, ConversationRead
from backend.models.message import Message, MessageRead
from backend.todo_agents.todo_agent import process_message
from backend.api.tasks import get_current_user

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/{user_id}", response_model=dict)
async def chat_with_agent(
    user_id: str,
    message: str,
    conversation_id: Optional[str] = None,
    current_user = Depends(get_current_user)
):
    """
    Endpoint to interact with the AI Todo Agent.
    """
    # Security check: Ensure authenticated user matches requested user_id
    if str(current_user.user_id) != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to access this agent")

    with Session(engine) as session:
        # 1. Handle Conversation
        if conversation_id:
            db_conv = session.get(Conversation, conversation_id)
            if not db_conv or str(db_conv.user_id) != user_id:
                raise HTTPException(status_code=404, detail="Conversation not found")
        else:
            # Create new conversation if none provided
            db_conv = Conversation(user_id=user_id, title=message[:50], status="active")
            session.add(db_conv)
            session.commit()
            session.refresh(db_conv)
            conversation_id = str(db_conv.id)

        # 2. Retrieve History
        history_statement = select(Message).where(Message.conversation_id == db_conv.id).order_by(Message.timestamp)
        db_messages = session.exec(history_statement).all()
        
        agent_history = []
        for msg in db_messages:
            agent_history.append({"role": msg.role, "content": msg.content})

        # 3. Store User Message
        user_msg = Message(
            conversation_id=db_conv.id,
            role="user",
            content=message,
            timestamp=datetime.utcnow()
        )
        session.add(user_msg)
        
        # 4. Process with Agent
        try:
            agent_response = await process_message(user_id, message, agent_history)
        except Exception as e:
            import traceback
            print(traceback.format_exc())
            raise HTTPException(status_code=500, detail=f"Agent Error: {str(e)}")

        # 5. Store Assistant Message
        assistant_msg = Message(
            conversation_id=db_conv.id,
            role="assistant",
            content=agent_response,
            timestamp=datetime.utcnow()
        )
        session.add(assistant_msg)
        
        # Update conversation timestamp
        db_conv.updated_at = datetime.utcnow()
        session.add(db_conv)
        
        session.commit()

        return {
            "conversation_id": conversation_id,
            "response": agent_response
        }

@router.get("/conversations/{user_id}", response_model=List[ConversationRead])
def get_user_conversations(user_id: str, current_user = Depends(get_current_user)):
    """List all conversations for a user."""
    # Security check: Ensure authenticated user matches requested user_id
    if str(current_user.user_id) != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to access these conversations")
        
    with Session(engine) as session:
        statement = select(Conversation).where(Conversation.user_id == user_id).order_by(Conversation.updated_at.desc())
        results = session.exec(statement).all()
        return list(results)

@router.get("/conversations/{conversation_id}/messages", response_model=List[dict])
def get_conversation_messages(conversation_id: str, current_user = Depends(get_current_user)):
    """Get all messages in a conversation."""
    with Session(engine) as session:
        db_conv = session.get(Conversation, conversation_id)
        if not db_conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Security check: Ensure conversation belongs to the authenticated user
        if str(db_conv.user_id) != str(current_user.user_id):
            raise HTTPException(status_code=403, detail="Not authorized to access these messages")
            
        statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.timestamp)
        results = session.exec(statement).all()
        return [{"role": m.role, "content": m.content, "timestamp": m.timestamp} for m in results]
