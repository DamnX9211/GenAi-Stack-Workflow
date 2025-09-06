import os
import asyncio
from typing import Dict, Any, List
from serpapi import GoogleSearch
from components.base import BaseComponent

class WebSearchComponent(BaseComponent):
    """Component for web search functionality"""

    component_type = "web_search"
    description = "Searches the web for information using SerpAPI"

    def __init__(self):
        self.serpapi_key = os.getenv("SERPAPI_API_KEY")

    async def execute(self, context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute web search component"""
        query = context.get("processed_query", context.get("query", ""))

        if not query or not self.serpapi_key:
            return {"web_search_results": "", "sources": []}

        try:
            # Perform web search
            web_results = await self._perform_web_search(query, config)

            # Format results for LLM context
            web_search_results = self._format_web_results(web_results)

            return {
                "web_search_results": web_search_results,
                "sources": web_results,
                "search_query": query
            }

        except Exception as e:
            print(f"Web search error: {str(e)}")
            return {"web_search_results": "", "sources": [], "error": str(e)}

    async def _perform_web_search(
        self, query: str, config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Perform web search using SerpAPI"""
        if not self.serpapi_key:
            return []

        try:
            search = GoogleSearch({
                "q": query,
                "api_key": self.serpapi_key,
                "num": config.get("max_results", 5)
            })

            results = search.get_dict()
            web_results = []

            if "organic_results" in results:
                for result in results["organic_results"][:config.get("max_results", 5)]:
                    web_results.append({
                        "type": "web_search",
                        "title": result.get("title", ""),
                        "snippet": result.get("snippet", ""),
                        "link": result.get("link", ""),
                        "relevance": "medium"
                    })

            return web_results

        except Exception as e:
            print(f"Web search API error: {str(e)}")
            return []

    def _format_web_results(self, web_results: List[Dict[str, Any]]) -> str:
        """Format web search results for LLM context"""
        if not web_results:
            return ""

        formatted_results = []
        for i, result in enumerate(web_results, 1):
            formatted_results.append(
                f"{i}. {result.get('title', 'Untitled')}\n"
                f"   {result.get('snippet', 'No snippet available')}\n"
                f"   Source: {result.get('link', 'N/A')}"
            )

        return "\n\n".join(formatted_results)

    def get_config_schema(self) -> Dict[str, Any]:
        """Return configuration schema"""
        return {
            "type": "object",
            "properties": {
                "max_results": {
                    "type": "integer",
                    "default": 5,
                    "minimum": 1,
                    "maximum": 10,
                    "description": "Maximum number of search results"
                },
                "api_key": {
                    "type": "string",
                    "description": "SerpAPI key for web search"
                }
            }
        }