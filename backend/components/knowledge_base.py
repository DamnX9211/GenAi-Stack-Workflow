import os
import asyncio
from typing import Dict, Any, List
import chromadb
from chromadb.config import Settings
import openai
from openai import OpenAI
from components.base import BaseComponent

class KnowledgeBaseComponent(BaseComponent):
    """Component for document processing and semantic search"""

    component_type = "knowledge_base"
    description = "Processes documents and performs semantic search"

    def __init__(self):
        # Initialize ChromaDB client
        chroma_path = os.getenv("CHROMA_DB_PATH", "./chroma_db")
        self.chroma_client = chromadb.PersistentClient(path=chroma_path)

        # Initialize OpenAI client
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if openai_api_key:
            self.openai_client = OpenAI(api_key=openai_api_key)
        else:
            self.openai_client = None

    async def execute(self, context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute knowledge base component"""
        query = context.get("processed_query", context.get("query", ""))
        workflow_id = context.get("workflow_id")

        if not query:
            return {"relevant_documents": [], "context": ""}

        try:
            # Get or create collection for this workflow
            collection_name = f"workflow_{workflow_id}" if workflow_id else "default"
            collection = self._get_or_create_collection(collection_name)

            # Perform semantic search
            relevant_docs = await self._search_documents(
                collection, query, config
            )

            # Build context from relevant documents
            context_text = self._build_context(relevant_docs, config)

            return {
                "relevant_documents": relevant_docs,
                "context": context_text,
                "search_query": query
            }

        except Exception as e:
            print(f"Knowledge base error: {str(e)}")
            return {"relevant_documents": [], "context": "", "error": str(e)}

    def _get_or_create_collection(self, collection_name: str):
        """Get or create a ChromaDB collection"""
        try:
            return self.chroma_client.get_collection(collection_name)
        except:
            return self.chroma_client.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )

    async def _search_documents(
        self, collection, query: str, config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Search for relevant documents"""
        try:
            if not self.openai_client:
                return []

            # Generate query embedding
            embedding_model = config.get("embedding_model", "text-embedding-3-small")
            query_embedding = await self._get_embedding(query, embedding_model)

            if not query_embedding:
                return []

            # Search in collection
            max_results = config.get("max_results", 5)
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=max_results
            )

            # Format results
            documents = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    documents.append({
                        "content": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"][0] else {},
                        "distance": results["distances"][0][i] if results["distances"][0] else 0
                    })

            return documents

        except Exception as e:
            print(f"Document search error: {str(e)}")
            return []

    async def _get_embedding(self, text: str, model: str) -> List[float]:
        """Generate embedding for text"""
        try:
            if not self.openai_client:
                return []

            response = self.openai_client.embeddings.create(
                input=text,
                model=model
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Embedding error: {str(e)}")
            return []

    def _build_context(self, documents: List[Dict[str, Any]], config: Dict[str, Any]) -> str:
        """Build context string from relevant documents"""
        if not documents:
            return ""

        similarity_threshold = config.get("similarity_threshold", 0.7)
        context_parts = []

        for doc in documents:
            # Filter by similarity threshold
            if doc.get("distance", 1.0) < (1.0 - similarity_threshold):
                context_parts.append(doc["content"])

        return "\n\n".join(context_parts)

    def get_config_schema(self) -> Dict[str, Any]:
        """Return configuration schema"""
        return {
            "type": "object",
            "properties": {
                "max_documents": {
                    "type": "integer",
                    "default": 10,
                    "minimum": 1,
                    "maximum": 100,
                    "description": "Maximum number of documents to process"
                },
                "chunk_size": {
                    "type": "integer",
                    "default": 1000,
                    "minimum": 100,
                    "maximum": 2000,
                    "description": "Size of text chunks"
                },
                "chunk_overlap": {
                    "type": "integer",
                    "default": 200,
                    "minimum": 0,
                    "maximum": 500,
                    "description": "Overlap between chunks"
                },
                "similarity_threshold": {
                    "type": "number",
                    "default": 0.7,
                    "minimum": 0.0,
                    "maximum": 1.0,
                    "description": "Minimum similarity threshold"
                },
                "max_results": {
                    "type": "integer",
                    "default": 5,
                    "minimum": 1,
                    "maximum": 20,
                    "description": "Maximum search results"
                },
                "embedding_model": {
                    "type": "string",
                    "default": "text-embedding-3-small",
                    "enum": ["text-embedding-3-small", "text-embedding-3-large", "text-embedding-ada-002"],
                    "description": "Embedding model to use"
                }
            }
        }