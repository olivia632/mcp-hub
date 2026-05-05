"""Notion integration for MCP Hub."""

import logging
from typing import Any, Dict, List, Optional
import httpx

from mcp_hub.core.base import BaseIntegration
from mcp_hub.core.oauth2 import OAuth2Handler, Token
from mcp_hub.core.rate_limit import RateLimiter
from mcp_hub.core.retry import RetryHandler


logger = logging.getLogger(__name__)


class NotionIntegration(BaseIntegration):
    """Notion integration for database and page management."""

    def __init__(
        self,
        oauth2_handler: OAuth2Handler,
        rate_limiter: Optional[RateLimiter] = None,
        retry_handler: Optional[RetryHandler] = None,
    ):
        """Initialize Notion integration."""
        super().__init__(
            name="notion",
            oauth2_handler=oauth2_handler,
            rate_limiter=rate_limiter,
            retry_handler=retry_handler,
        )
        self.api_base_url = "https://api.notion.com/v1"
        self.api_version = "2022-06-28"

    async def authenticate(self, code: str) -> bool:
        """Authenticate using Notion authorization code."""
        try:
            token = await self.oauth2_handler.exchange_code_for_token(code)
            logger.info("Notion authentication successful")
            return True
        except Exception as e:
            logger.error(f"Notion authentication failed: {e}")
            return False

    async def get_tools(self) -> List[Dict[str, Any]]:
        """Get list of available Notion tools."""
        return [
            {
                "name": "search",
                "description": "Search for pages and databases",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query",
                        },
                    },
                },
            },
            {
                "name": "get_page",
                "description": "Get a page by ID",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "page_id": {
                            "type": "string",
                            "description": "Page ID",
                        },
                    },
                    "required": ["page_id"],
                },
            },
            {
                "name": "get_database",
                "description": "Get a database by ID",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "database_id": {
                            "type": "string",
                            "description": "Database ID",
                        },
                    },
                    "required": ["database_id"],
                },
            },
            {
                "name": "query_database",
                "description": "Query a database for pages",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "database_id": {
                            "type": "string",
                            "description": "Database ID",
                        },
                        "filter": {
                            "type": "object",
                            "description": "Query filter",
                        },
                        "sorts": {
                            "type": "array",
                            "description": "Sort options",
                        },
                        "page_size": {
                            "type": "integer",
                            "description": "Results per page",
                            "default": 100,
                        },
                    },
                    "required": ["database_id"],
                },
            },
            {
                "name": "create_page",
                "description": "Create a new page",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "parent_id": {
                            "type": "string",
                            "description": "Parent page or database ID",
                        },
                        "properties": {
                            "type": "object",
                            "description": "Page properties",
                        },
                        "children": {
                            "type": "array",
                            "description": "Page content blocks",
                        },
                    },
                    "required": ["parent_id"],
                },
            },
            {
                "name": "update_page",
                "description": "Update a page's properties",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "page_id": {
                            "type": "string",
                            "description": "Page ID to update",
                        },
                        "properties": {
                            "type": "object",
                            "description": "Updated properties",
                        },
                    },
                    "required": ["page_id", "properties"],
                },
            },
            {
                "name": "get_block_children",
                "description": "Get child blocks of a page",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "block_id": {
                            "type": "string",
                            "description": "Block ID",
                        },
                        "page_size": {
                            "type": "integer",
                            "description": "Results per page",
                            "default": 100,
                        },
                    },
                    "required": ["block_id"],
                },
            },
        ]

    async def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a Notion tool."""
        if tool_name == "search":
            return await self.search(query=kwargs.get("query"))
        elif tool_name == "get_page":
            return await self.get_page(page_id=kwargs["page_id"])
        elif tool_name == "get_database":
            return await self.get_database(database_id=kwargs["database_id"])
        elif tool_name == "query_database":
            return await self.query_database(
                database_id=kwargs["database_id"],
                filter=kwargs.get("filter"),
                sorts=kwargs.get("sorts"),
                page_size=kwargs.get("page_size", 100),
            )
        elif tool_name == "create_page":
            return await self.create_page(
                parent_id=kwargs["parent_id"],
                properties=kwargs.get("properties", {}),
                children=kwargs.get("children", []),
            )
        elif tool_name == "update_page":
            return await self.update_page(
                page_id=kwargs["page_id"],
                properties=kwargs["properties"],
            )
        elif tool_name == "get_block_children":
            return await self.get_block_children(
                block_id=kwargs["block_id"],
                page_size=kwargs.get("page_size", 100),
            )
        else:
            raise ValueError(f"Unknown tool: {tool_name}")

    async def _make_request(
        self,
        method: str,
        url: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Make Notion API request."""
        headers = self.oauth2_handler.get_authorization_header()
        headers["Notion-Version"] = self.api_version
        headers["Content-Type"] = "application/json"

        async with httpx.AsyncClient() as client:
            response = await client.request(
                method,
                url,
                headers=headers,
                **kwargs
            )
            response.raise_for_status()
            return response.json()

    async def search(self, query: Optional[str] = None) -> Dict[str, Any]:
        """Search for pages and databases."""
        payload = {}
        if query:
            payload["query"] = query
        return await self._call_api(
            "POST",
            f"{self.api_base_url}/search",
            json=payload,
        )

    async def get_page(self, page_id: str) -> Dict[str, Any]:
        """Get a page by ID."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/pages/{page_id}",
        )

    async def get_database(self, database_id: str) -> Dict[str, Any]:
        """Get a database by ID."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/databases/{database_id}",
        )

    async def query_database(
        self,
        database_id: str,
        filter: Optional[Dict[str, Any]] = None,
        sorts: Optional[List[Dict[str, Any]]] = None,
        page_size: int = 100,
    ) -> Dict[str, Any]:
        """Query a database."""
        payload = {"page_size": page_size}
        if filter:
            payload["filter"] = filter
        if sorts:
            payload["sorts"] = sorts
        return await self._call_api(
            "POST",
            f"{self.api_base_url}/databases/{database_id}/query",
            json=payload,
        )

    async def create_page(
        self,
        parent_id: str,
        properties: Dict[str, Any],
        children: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Create a new page."""
        payload = {
            "parent": {"page_id": parent_id},
            "properties": properties,
        }
        if children:
            payload["children"] = children
        return await self._call_api(
            "POST",
            f"{self.api_base_url}/pages",
            json=payload,
        )

    async def update_page(
        self,
        page_id: str,
        properties: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Update a page's properties."""
        return await self._call_api(
            "PATCH",
            f"{self.api_base_url}/pages/{page_id}",
            json={"properties": properties},
        )

    async def get_block_children(
        self,
        block_id: str,
        page_size: int = 100,
    ) -> Dict[str, Any]:
        """Get child blocks of a page."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/blocks/{block_id}/children",
            params={"page_size": page_size},
        )
