import os
import asyncio
from typing import Dict, Any, List
import openai
from openai import OpenAI
import google.generativeai as genai
from serpapi import GoogleSearch
from components.base import BaseComponent

class LLMEngineComponent(BaseComponent):
    """Component for LLM processing with optional web search and context"""

    component_type = "llm_engine"
    description = "Processes queries using LLM with optional web search and context"

    def __init__(self):
        # Initialize OpenAI client
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if openai_api_key:
            self.openai_client = OpenAI(api_key=openai_api_key)
        else:
            self.openai_client = None

        # Initialize Gemini
        gemini_api_key = os.getenv("GEMINI_API_KEY")
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)

        # SerpAPI key
        self.serpapi_key = os.getenv("SERPAPI_API_KEY")

    async def execute(self, context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute LLM engine component"""
        query = context.get("processed_query", context.get("query", ""))
        knowledge_context = context.get("context", "")
        web_search_results = context.get("web_search_results", "")

        if not query:
            return {"response": "No query provided", "sources": []}

        try:
            # Prepare the prompt
            system_prompt = config.get("prompt", "You are a helpful assistant.")

            # Add context if available
            if knowledge_context:
                system_prompt += f"\n\nContext information:\n{knowledge_context}"

            # Add web search results if available
            if web_search_results:
                system_prompt += f"\n\nWeb search results:\n{web_search_results}"

            # Generate response using configured LLM
            model_name = config.get("model", "gpt-3.5-turbo")

            if model_name.lower().startswith("gemini"):
                response = await self._generate_gemini_response(
                    query, system_prompt, config
                )
            else:
                response = await self._generate_openai_response(
                    query, system_prompt, config
                )

            # Prepare sources
            sources = []
            if knowledge_context:
                sources.append({
                    "type": "knowledge_base",
                    "content": "Document-based context",
                    "relevance": "high"
                })

            if web_search_results:
                sources.append({
                    "type": "web_search",
                    "content": "Web search results",
                    "relevance": "medium"
                })

            return {
                "response": response,
                "sources": sources,
                "model_used": model_name,
                "query": query
            }

        except Exception as e:
            print(f"LLM Engine error: {str(e)}")
            return {
                "response": f"Error generating response: {str(e)}",
                "sources": [],
                "error": str(e)
            }

    async def _generate_openai_response(
        self, query: str, system_prompt: str, config: Dict[str, Any]
    ) -> str:
        """Generate response using OpenAI"""
        try:
            if not self.openai_client:
                raise Exception("OpenAI client not configured")

            model_name = config.get("model", "gpt-3.5-turbo")
            temperature = config.get("temperature", 0.7)
            max_tokens = config.get("max_tokens", 1000)

            response = self.openai_client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )

            return response.choices[0].message.content

        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")

    async def _generate_gemini_response(
        self, query: str, system_prompt: str, config: Dict[str, Any]
    ) -> str:
        """Generate response using Gemini"""
        try:
            model_name = config.get("model", "gemini-pro")
            temperature = config.get("temperature", 0.7)

            model = genai.GenerativeModel(model_name)

            # Combine system prompt and query
            full_prompt = f"{system_prompt}\n\nUser query: {query}"

            response = model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=config.get("max_tokens", 1000)
                )
            )

            return response.text

        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")

    def get_config_schema(self) -> Dict[str, Any]:
        """Return configuration schema"""
        return {
            "type": "object",
            "properties": {
                "model": {
                    "type": "string",
                    "default": "gpt-3.5-turbo",
                    "enum": [
                        "gpt-3.5-turbo",
                        "gpt-4",
                        "gpt-4-turbo",
                        "gemini-pro",
                        "gemini-pro-vision"
                    ],
                    "description": "LLM model to use"
                },
                "temperature": {
                    "type": "number",
                    "default": 0.7,
                    "minimum": 0.0,
                    "maximum": 2.0,
                    "description": "Temperature for response generation"
                },
                "max_tokens": {
                    "type": "integer",
                    "default": 1000,
                    "minimum": 1,
                    "maximum": 4000,
                    "description": "Maximum tokens in response"
                },
                "prompt": {
                    "type": "string",
                    "default": "You are a helpful assistant.",
                    "description": "System prompt for the LLM"
                },
                "api_key": {
                    "type": "string",
                    "description": "API key for the LLM service"
                }
            }
        }