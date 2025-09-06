from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import json

from database import get_db
from schemas import *
from models import Workflow, ComponentConfig
from workflow_engine import WorkflowEngine

router = APIRouter()
workflow_engine = WorkflowEngine()

@router.post("/", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
async def create_workflow(
    workflow: WorkflowCreate,
    db: Session = Depends(get_db)
):
    """Create a new workflow"""
    try:
        # Validate workflow definition
        if not workflow.definition:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Workflow definition is required"
            )

        # Create workflow in database
        db_workflow = Workflow(
            name=workflow.name,
            description=workflow.description,
            definition=workflow.definition
        )
        db.add(db_workflow)
        db.commit()
        db.refresh(db_workflow)

        return db_workflow

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create workflow: {str(e)}"
        )

@router.get("/", response_model=List[WorkflowResponse])
async def get_workflows(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all workflows with pagination"""
    workflows = db.query(Workflow).offset(skip).limit(limit).all()
    return workflows

@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific workflow by ID"""
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    return workflow

@router.put("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: int,
    workflow_update: WorkflowUpdate,
    db: Session = Depends(get_db)
):
    """Update a workflow"""
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )

    # Update fields
    update_data = workflow_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workflow, field, value)

    try:
        db.commit()
        db.refresh(workflow)
        return workflow
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update workflow: {str(e)}"
        )

@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workflow(
    workflow_id: int,
    db: Session = Depends(get_db)
):
    """Delete a workflow"""
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )

    try:
        db.delete(workflow)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete workflow: {str(e)}"
        )

@router.post("/execute", response_model=WorkflowExecutionResponse)
async def execute_workflow(
    execution_request: WorkflowExecutionRequest,
    db: Session = Depends(get_db)
):
    """Execute a workflow with the given query"""
    # Get workflow
    workflow = db.query(Workflow).filter(
        Workflow.id == execution_request.workflow_id
    ).first()

    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )

    if not workflow.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workflow is not active"
        )

    try:
        # Execute workflow
        result = await workflow_engine.execute_workflow(
            workflow_definition=workflow.definition,
            query=execution_request.query,
            session_id=execution_request.session_id
        )

        return WorkflowExecutionResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Workflow execution failed: {str(e)}"
        )

@router.post("/validate")
async def validate_workflow(workflow_definition: Dict[str, Any]):
    """Validate a workflow definition"""
    try:
        nodes = workflow_definition.get("nodes", [])
        edges = workflow_definition.get("edges", [])

        # Basic validation
        if not nodes:
            return {"valid": False, "errors": ["Workflow must have at least one node"]}

        # Check for required node types
        node_types = {node.get("type", "").lower() for node in nodes}
        required_types = {"user_query", "output"}

        errors = []
        if not required_types.issubset(node_types):
            missing_types = required_types - node_types
            errors.append(f"Missing required node types: {', '.join(missing_types)}")

        # Validate connections
        node_ids = {node.get("id") for node in nodes}
        for edge in edges:
            if edge.get("source") not in node_ids:
                errors.append(f"Edge source '{edge.get('source')}' not found in nodes")
            if edge.get("target") not in node_ids:
                errors.append(f"Edge target '{edge.get('target')}' not found in nodes")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": []
        }

    except Exception as e:
        return {
            "valid": False,
            "errors": [f"Validation error: {str(e)}"]
        }

@router.get("/components/schemas")
async def get_component_schemas():
    """Get configuration schemas for all components"""
    schemas = {}
    for component_type, component in workflow_engine.components.items():
        schemas[component_type] = component.get_config_schema()
    return schemas