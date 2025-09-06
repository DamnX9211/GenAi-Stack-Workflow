from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from enum import Enum

class ComponentType(str, Enum):
    USER_QUERY = "user_query"
    KNOWLEDGE_BASE = "knowledge_base"
    LLM_ENGINE = "llm_engine"
    OUTPUT = "output"
    WEB_SEARCH = "web_search"

class MessageType(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

# Base schemas
class WorkflowBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    definition: Dict[str, Any] = Field(..., description="React Flow workflow definition")

class WorkflowCreate(WorkflowBase):
    pass

class WorkflowUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    definition: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

class WorkflowResponse(WorkflowBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Document schemas
class DocumentBase(BaseModel):
    filename: str
    workflow_id: int

class DocumentResponse(DocumentBase):
    id: int
    file_path: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    embedding_status: str
    created_at: datetime

    class Config:
        from_attributes = True

# Chat schemas
class ChatMessageBase(BaseModel):
    content: str = Field(..., min_length=1)
    message_type: MessageType

class ChatMessageCreate(ChatMessageBase):
    session_id: int
    message_metadata: Optional[Dict[str, Any]] = None

class ChatMessageResponse(ChatMessageBase):
    id: int
    session_id: int
    message_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ChatSessionBase(BaseModel):
    session_id: str
    workflow_id: int

class ChatSessionCreate(ChatSessionBase):
    pass

class ChatSessionResponse(ChatSessionBase):
    id: int
    created_at: datetime
    messages: List[ChatMessageResponse] = []

    class Config:
        from_attributes = True

# Workflow execution schemas
class WorkflowExecutionRequest(BaseModel):
    workflow_id: int
    query: str = Field(..., min_length=1)
    session_id: Optional[str] = None

class WorkflowExecutionResponse(BaseModel):
    response: str
    session_id: str
    execution_time: float
    sources: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None

# File upload schema
class FileUploadResponse(BaseModel):
    filename: str
    file_size: int
    file_path: str
    document_id: int
    status: str