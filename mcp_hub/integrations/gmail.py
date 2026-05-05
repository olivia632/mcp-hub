"""Gmail integration for MCP Hub."""

import logging
from typing import Any, Dict, List, Optional
import httpx

from mcp_hub.core.base import BaseIntegration
from mcp_hub.core.oauth2 import OAuth2Handler, Token
from mcp_hub.core.rate_limit import RateLimiter
from mcp_hub.core.retry import RetryHandler


logger = logging.getLogger(__name__)


class GmailIntegration(BaseIntegration):
    """Gmail integration for email management."""

    def __init__(
        self,
        oauth2_handler: OAuth2Handler,
        rate_limiter: Optional[RateLimiter] = None,
        retry_handler: Optional[RetryHandler] = None,
    ):
        """Initialize Gmail integration."""
        super().__init__(
            name="gmail",
            oauth2_handler=oauth2_handler,
            rate_limiter=rate_limiter,
            retry_handler=retry_handler,
        )
        self.api_base_url = "https://www.googleapis.com/gmail/v1"

    async def authenticate(self, code: str) -> bool:
        """Authenticate using Gmail authorization code."""
        try:
            token = await self.oauth2_handler.exchange_code_for_token(code)
            logger.info("Gmail authentication successful")
            return True
        except Exception as e:
            logger.error(f"Gmail authentication failed: {e}")
            return False

    async def get_tools(self) -> List[Dict[str, Any]]:
        """Get list of available Gmail tools."""
        return [
            {
                "name": "get_profile",
                "description": "Get Gmail account profile",
                "inputSchema": {
                    "type": "object",
                    "properties": {},
                },
            },
            {
                "name": "list_messages",
                "description": "List messages in mailbox",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "q": {
                            "type": "string",
                            "description": "Gmail query (e.g., 'from:example@gmail.com')",
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum number of messages to return",
                            "default": 10,
                        },
                    },
                },
            },
            {
                "name": "get_message",
                "description": "Get a specific message by ID",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "message_id": {
                            "type": "string",
                            "description": "Message ID",
                        },
                    },
                    "required": ["message_id"],
                },
            },
            {
                "name": "list_labels",
                "description": "List all labels in Gmail account",
                "inputSchema": {
                    "type": "object",
                    "properties": {},
                },
            },
            {
                "name": "get_label",
                "description": "Get details about a specific label",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "label_id": {
                            "type": "string",
                            "description": "Label ID",
                        },
                    },
                    "required": ["label_id"],
                },
            },
            {
                "name": "search_messages",
                "description": "Search messages using Gmail query syntax",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Gmail search query",
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum results",
                            "default": 10,
                        },
                    },
                    "required": ["query"],
                },
            },
        ]

    async def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a Gmail tool."""
        if tool_name == "get_profile":
            return await self.get_profile()
        elif tool_name == "list_messages":
            return await self.list_messages(
                q=kwargs.get("q"),
                max_results=kwargs.get("max_results", 10),
            )
        elif tool_name == "get_message":
            return await self.get_message(message_id=kwargs["message_id"])
        elif tool_name == "list_labels":
            return await self.list_labels()
        elif tool_name == "get_label":
            return await self.get_label(label_id=kwargs["label_id"])
        elif tool_name == "search_messages":
            return await self.search_messages(
                query=kwargs["query"],
                max_results=kwargs.get("max_results", 10),
            )
        else:
            raise ValueError(f"Unknown tool: {tool_name}")

    async def _make_request(
        self,
        method: str,
        url: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Make Gmail API request."""
        headers = self.oauth2_handler.get_authorization_header()
        headers["Accept"] = "application/json"

        async with httpx.AsyncClient() as client:
            response = await client.request(
                method,
                url,
                headers=headers,
                **kwargs
            )
            response.raise_for_status()
            return response.json()

    async def get_profile(self) -> Dict[str, Any]:
        """Get Gmail profile."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/users/me/profile",
        )

    async def list_messages(
        self,
        q: Optional[str] = None,
        max_results: int = 10,
    ) -> Dict[str, Any]:
        """List messages in mailbox."""
        params = {"maxResults": max_results}
        if q:
            params["q"] = q
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/users/me/messages",
            params=params,
        )

    async def get_message(self, message_id: str) -> Dict[str, Any]:
        """Get a specific message."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/users/me/messages/{message_id}",
        )

    async def list_labels(self) -> Dict[str, Any]:
        """List all labels."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/users/me/labels",
        )

    async def get_label(self, label_id: str) -> Dict[str, Any]:
        """Get label details."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/users/me/labels/{label_id}",
        )

    async def search_messages(
        self,
        query: str,
        max_results: int = 10,
    ) -> Dict[str, Any]:
        """Search messages."""
        return await self.list_messages(q=query, max_results=max_results)
