from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Workflow(Base):
    """Workflow model to store workflow definitions"""
    __tablename__ = "workflows"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    definition = Column(JSON, nullable=False)  # Stores React Flow nodes and edges
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    # Relationships
    chat_sessions = relationship("ChatSession", back_populates="workflow", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="workflow", cascade="all, delete-orphan")

class Document(Base):
    """Document model to store uploaded documents"""
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String(100))
    text_content = Column(Text)
    embedding_status = Column(String(50), default="pending")  # pending, completed, failed
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    workflow = relationship("Workflow", back_populates="documents")

class ChatSession(Base):
    """Chat session model to store chat conversations"""
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), unique=True, nullable=False)
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    workflow = relationship("Workflow", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

class ChatMessage(Base):
    """Chat message model to store individual messages"""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"))
    message_type = Column(String(50), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    message_metadata = Column("metadata", JSON)  # Store additional metadata like sources, timestamps
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    session = relationship("ChatSession", back_populates="messages")

class ComponentConfig(Base):
    """Component configuration model to store component settings"""
    __tablename__ = "component_configs"

    id = Column(Integer, primary_key=True, index=True)
    component_id = Column(String(255), nullable=False)
    component_type = Column(String(100), nullable=False)
    config_data = Column(JSON, nullable=False)
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())