import asyncio
import time
import uuid
from typing import Dict, Any, List, Optional, Tuple
import json
import logging
from components.user_query import UserQueryComponent
from components.knowledge_base import KnowledgeBaseComponent
from components.llm_engine import LLMEngineComponent
from components.output import OutputComponent
from components.web_search import WebSearchComponent
from schemas import ComponentType

logger = logging.getLogger(__name__)

class WorkflowEngine:
    """Core engine for executing workflows"""

    def __init__(self):
        self.components = {
            ComponentType.USER_QUERY: UserQueryComponent(),
            ComponentType.KNOWLEDGE_BASE: KnowledgeBaseComponent(),
            ComponentType.LLM_ENGINE: LLMEngineComponent(),
            ComponentType.OUTPUT: OutputComponent(),
            ComponentType.WEB_SEARCH: WebSearchComponent()
        }

    async def execute_workflow(
        self, 
        workflow_definition: Dict[str, Any], 
        query: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Execute a complete workflow with the given query"""
        start_time = time.time()

        if not session_id:
            session_id = str(uuid.uuid4())

        try:
            # Parse workflow definition
            nodes = workflow_definition.get("nodes", [])
            edges = workflow_definition.get("edges", [])

            # Validate workflow structure
            if not self._validate_workflow(nodes, edges):
                raise ValueError("Invalid workflow structure")

            # Execute workflow steps
            result = await self._execute_workflow_steps(nodes, edges, query, session_id)

            execution_time = time.time() - start_time

            return {
                "response": result.get("final_response", result.get("response", "")),
                "session_id": session_id,
                "execution_time": execution_time,
                "sources": result.get("sources", []),
                "metadata": result.get("metadata", {})
            }

        except Exception as e:
            logger.error(f"Workflow execution failed: {str(e)}")
            execution_time = time.time() - start_time
            return {
                "response": f"Error executing workflow: {str(e)}",
                "session_id": session_id,
                "execution_time": execution_time,
                "sources": [],
                "metadata": {"error": True}
            }

    def _validate_workflow(self, nodes: List[Dict], edges: List[Dict]) -> bool:
        """Validate that the workflow has a valid structure"""
        if not nodes:
            return False

        # Check for required component types
        node_types = {node.get("type", "").lower() for node in nodes}
        required_types = {ComponentType.USER_QUERY, ComponentType.OUTPUT}

        if not required_types.issubset(node_types):
            return False

        # Check connectivity (simplified check)
        node_ids = {node.get("id") for node in nodes}
        for edge in edges:
            if edge.get("source") not in node_ids or edge.get("target") not in node_ids:
                return False

        return True

    async def _execute_workflow_steps(
        self, 
        nodes: List[Dict], 
        edges: List[Dict], 
        query: str, 
        session_id: str
    ) -> Dict[str, Any]:
        """Execute workflow steps in the correct order"""

        # Build execution graph
        execution_order = self._build_execution_order(nodes, edges)

        # Execute components in order
        context = {"query": query, "session_id": session_id, "workflow_id": None}

        for node_id in execution_order:
            node = next((n for n in nodes if n["id"] == node_id), None)
            if not node:
                continue

            component_type = node.get("type", "").lower()
            component_config = node.get("data", {}).get("config", {})

            if component_type in self.components:
                component = self.components[component_type]
                result = await component.execute(context, component_config)
                context.update(result)

        return context

    def _build_execution_order(self, nodes: List[Dict], edges: List[Dict]) -> List[str]:
        """Build the correct execution order based on workflow connections"""
        # Create adjacency list
        graph = {node["id"]: [] for node in nodes}
        in_degree = {node["id"]: 0 for node in nodes}

        for edge in edges:
            source = edge["source"]
            target = edge["target"]
            graph[source].append(target)
            in_degree[target] += 1

        # Topological sort
        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        result = []

        while queue:
            node_id = queue.pop(0)
            result.append(node_id)

            for neighbor in graph[node_id]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        return result

    def get_component_config_schema(self, component_type: str) -> Dict[str, Any]:
        """Get configuration schema for a specific component type"""
        if component_type in self.components:
            return self.components[component_type].get_config_schema()
        return {}