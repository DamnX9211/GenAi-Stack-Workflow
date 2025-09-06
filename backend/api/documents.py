from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
import uuid
from pathlib import Path
import fitz  # PyMuPDF

from database import get_db
from schemas import *
from models import Document, Workflow

router = APIRouter()

# Configure upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    workflow_id: int = Form(...),
    db: Session = Depends(get_db)
):
    """Upload and process a document"""

    # Validate workflow exists
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )

    # Validate file type
    allowed_extensions = {".pdf", ".txt", ".md"}
    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file_extension} not supported. Allowed: {', '.join(allowed_extensions)}"
        )

    try:
        # Generate unique filename
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = UPLOAD_DIR / unique_filename

        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract text content
        text_content = await extract_text_from_file(str(file_path), file_extension)

        # Create document record
        db_document = Document(
            filename=file.filename,
            file_path=str(file_path),
            file_size=file_path.stat().st_size,
            mime_type=file.content_type,
            text_content=text_content,
            workflow_id=workflow_id,
            embedding_status="pending"
        )

        db.add(db_document)
        db.commit()
        db.refresh(db_document)

        return FileUploadResponse(
            filename=file.filename,
            file_size=db_document.file_size,
            file_path=db_document.file_path,
            document_id=db_document.id,
            status="uploaded"
        )

    except Exception as e:
        if 'db_document' in locals():
            db.rollback()
        # Clean up file if something went wrong
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload document: {str(e)}"
        )

@router.get("/", response_model=List[DocumentResponse])
async def get_documents(
    workflow_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get documents with optional filtering by workflow"""
    query = db.query(Document)

    if workflow_id:
        query = query.filter(Document.workflow_id == workflow_id)

    documents = query.offset(skip).limit(limit).all()
    return documents

@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific document by ID"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    return document

@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Delete a document"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    try:
        # Remove file from filesystem
        file_path = Path(document.file_path)
        if file_path.exists():
            file_path.unlink()

        # Remove from database
        db.delete(document)
        db.commit()

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete document: {str(e)}"
        )

async def extract_text_from_file(file_path: str, file_extension: str) -> str:
    """Extract text from uploaded file"""
    try:
        if file_extension == ".pdf":
            # Extract text from PDF using PyMuPDF
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text

        elif file_extension in [".txt", ".md"]:
            # Read plain text file
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()

        else:
            raise ValueError(f"Unsupported file type: {file_extension}")

    except Exception as e:
        raise Exception(f"Text extraction failed: {str(e)}")