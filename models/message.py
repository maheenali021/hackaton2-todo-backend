from sqlmodel import SQLModel, Field, Column
from datetime import datetime
from typing import Optional
import uuid
from sqlalchemy import JSON

class MessageBase(SQLModel):
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id")
    role: str = Field(max_length=50)  # user, assistant, system, tool
    content: str = Field()

class Message(MessageBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    tool_calls: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    tool_responses: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class MessageCreate(MessageBase):
    tool_calls: Optional[dict] = None
    tool_responses: Optional[dict] = None

class MessageRead(MessageBase):
    id: uuid.UUID
    tool_calls: Optional[dict]
    tool_responses: Optional[dict]
    timestamp: datetime
    created_at: datetime
