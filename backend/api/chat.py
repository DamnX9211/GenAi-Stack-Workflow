from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from database import get_db
from schemas import *
from models import ChatSession, ChatMessage, Workflow
from workflow_engine import WorkflowEngine

router = APIRouter()
workflow_engine = WorkflowEngine()

@router.post("/query", response_model=WorkflowExecutionResponse)
async def send_chat_query(
    query_request: WorkflowExecutionRequest,
    db: Session = Depends(get_db)
):
    """Send a query to the workflow and get response"""

    # Get or create chat session
    session_id = query_request.session_id or str(uuid.uuid4())

    chat_session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id
    ).first()

    if not chat_session:
        chat_session = ChatSession(
            session_id=session_id,
            workflow_id=query_request.workflow_id
        )
        db.add(chat_session)
        db.commit()
        db.refresh(chat_session)

    # Save user message (using message_metadata field)
    user_message = ChatMessage(
        session_id=chat_session.id,
        message_type=MessageType.USER,
        content=query_request.query,
        message_metadata={"timestamp": "now"}
    )
    db.add(user_message)

    try:
        # Execute workflow
        workflow = db.query(Workflow).filter(
            Workflow.id == query_request.workflow_id
        ).first()

        if not workflow:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workflow not found"
            )

        # Execute workflow with workflow_id in context
        result = await workflow_engine.execute_workflow(
            workflow_definition=workflow.definition,
            query=query_request.query,
            session_id=session_id
        )

        # Save assistant response (using message_metadata field)
        assistant_message = ChatMessage(
            session_id=chat_session.id,
            message_type=MessageType.ASSISTANT,
            content=result.get("response", ""),
            message_metadata={
                "sources": result.get("sources", []),
                "execution_time": result.get("execution_time", 0),
                "model_info": result.get("metadata", {})
            }
        )
        db.add(assistant_message)
        db.commit()

        # Update session_id in result
        result["session_id"] = session_id

        return WorkflowExecutionResponse(**result)

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat query failed: {str(e)}"
        )

@router.get("/history/{session_id}", response_model=ChatSessionResponse)
async def get_chat_history(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get chat history for a session"""

    chat_session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id
    ).first()

    if not chat_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    return chat_session

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def get_chat_sessions(
    workflow_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get chat sessions with optional filtering by workflow"""

    query = db.query(ChatSession)

    if workflow_id:
        query = query.filter(ChatSession.workflow_id == workflow_id)

    sessions = query.offset(skip).limit(limit).all()
    return sessions

@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Delete a chat session and all its messages"""

    chat_session = db.query(ChatSession).filter(
        ChatSession.session_id == session_id
    ).first()

    if not chat_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    try:
        # Delete all messages in the session
        db.query(ChatMessage).filter(
            ChatMessage.session_id == chat_session.id
        ).delete()

        # Delete the session
        db.delete(chat_session)
        db.commit()

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete chat session: {str(e)}"
        )