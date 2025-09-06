import asyncio
from typing import Dict, Any, List
from components.base import BaseComponent

class OutputComponent(BaseComponent):
    """Component for formatting and presenting the final response"""

    component_type = "output"
    description = "Formats and presents the final response to the user"

    async def execute(self, context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute output component"""
        response = context.get("response", "")
        sources = context.get("sources", [])

        if not response:
            return {"final_response": "No response generated"}

        # Format the response based on configuration
        format_type = config.get("format", "text")
        show_sources = config.get("show_sources", True)

        formatted_response = self._format_response(
            response, sources, format_type, show_sources, context
        )

        return {
            "final_response": formatted_response,
            "raw_response": response,
            "formatted_sources": self._format_sources(sources) if show_sources else [],
            "metadata": self._extract_metadata(context)
        }

    def _format_response(
        self, 
        response: str, 
        sources: List[Dict[str, Any]], 
        format_type: str,
        show_sources: bool,
        context: Dict[str, Any]
    ) -> str:
        """Format the response based on the specified format type"""

        if format_type == "markdown":
            formatted = self._format_as_markdown(response, sources, show_sources)
        elif format_type == "html":
            formatted = self._format_as_html(response, sources, show_sources)
        else:
            formatted = response

        return formatted

    def _format_as_markdown(
        self, response: str, sources: List[Dict[str, Any]], show_sources: bool
    ) -> str:
        """Format response as markdown"""
        formatted = response

        if show_sources and sources:
            formatted += "\n\n---\n\n**Sources:**\n\n"

            for i, source in enumerate(sources, 1):
                if source.get("type") == "web_search":
                    formatted += f"{i}. **{source.get('title', 'Web Result')}**\n"
                    formatted += f"   {source.get('snippet', '')}\n"
                    formatted += f"   [Link]({source.get('link', '#')})\n\n"
                elif source.get("type") == "knowledge_base":
                    formatted += f"{i}. **Document Context**\n"
                    formatted += f"   {source.get('content', 'Document-based information')}\n\n"

        return formatted

    def _format_as_html(
        self, response: str, sources: List[Dict[str, Any]], show_sources: bool
    ) -> str:
        """Format response as HTML"""
        # Convert markdown-like response to HTML (basic conversion)
        formatted = response.replace("\n", "<br>")
        formatted = f"<div class='response'>{formatted}</div>"

        if show_sources and sources:
            formatted += "<hr><h3>Sources:</h3><ol>"

            for source in sources:
                if source.get("type") == "web_search":
                    formatted += f"<li><strong>{source.get('title', 'Web Result')}</strong><br>"
                    formatted += f"{source.get('snippet', '')}<br>"
                    formatted += f"<a href='{source.get('link', '#')}' target='_blank'>View Source</a></li>"
                elif source.get("type") == "knowledge_base":
                    formatted += f"<li><strong>Document Context</strong><br>"
                    formatted += f"{source.get('content', 'Document-based information')}</li>"

            formatted += "</ol>"

        return formatted

    def _format_sources(self, sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format sources for structured output"""
        formatted_sources = []

        for source in sources:
            formatted_source = {
                "type": source.get("type", "unknown"),
                "title": source.get("title", "Untitled"),
                "relevance": source.get("relevance", "medium")
            }

            if source.get("type") == "web_search":
                formatted_source.update({
                    "snippet": source.get("snippet", ""),
                    "url": source.get("link", ""),
                })
            elif source.get("type") == "knowledge_base":
                formatted_source.update({
                    "content_preview": source.get("content", "")[:200] + "..." if len(source.get("content", "")) > 200 else source.get("content", ""),
                })

            formatted_sources.append(formatted_source)

        return formatted_sources

    def _extract_metadata(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Extract metadata from context"""
        metadata = {}

        if "model_used" in context:
            metadata["model"] = context["model_used"]

        if "search_query" in context:
            metadata["search_query"] = context["search_query"]

        if "query_length" in context:
            metadata["query_length"] = context["query_length"]

        return metadata

    def get_config_schema(self) -> Dict[str, Any]:
        """Return configuration schema"""
        return {
            "type": "object",
            "properties": {
                "format": {
                    "type": "string",
                    "default": "text",
                    "enum": ["text", "markdown", "html"],
                    "description": "Output format type"
                },
                "show_sources": {
                    "type": "boolean",
                    "default": True,
                    "description": "Show sources in the response"
                },
                "output_text": {
                    "type": "string",
                    "default": "Output will be generated based on query",
                    "description": "Default output text"
                }
            }
        }