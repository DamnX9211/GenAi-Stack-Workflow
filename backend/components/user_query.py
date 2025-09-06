import asyncio
from typing import Dict, Any
from components.base import BaseComponent

class UserQueryComponent(BaseComponent):
    """Component for handling user input queries"""

    component_type = "user_query"
    description = "Entry point component that accepts user queries"

    async def execute(self, context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute user query component"""
        query = context.get("query", "")

        # Validate query
        max_length = config.get("max_length", 1000)
        if len(query) > max_length:
            query = query[:max_length]

        # Process query (basic cleaning)
        processed_query = query.strip()

        return {
            "processed_query": processed_query,
            "original_query": query,
            "query_length": len(processed_query)
        }

    def get_config_schema(self) -> Dict[str, Any]:
        """Return configuration schema"""
        return {
            "type": "object",
            "properties": {
                "placeholder_text": {
                    "type": "string",
                    "default": "Enter your question...",
                    "description": "Placeholder text for the input field"
                },
                "max_length": {
                    "type": "integer",
                    "default": 1000,
                    "minimum": 10,
                    "maximum": 5000,
                    "description": "Maximum length of the query"
                }
            }
        }