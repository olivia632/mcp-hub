"""Base integration class."""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from mcp_hub.core.oauth2 import OAuth2Handler, Token
from mcp_hub.core.rate_limit import RateLimiter
from mcp_hub.core.retry import RetryHandler


logger = logging.getLogger(__name__)


class BaseIntegration(ABC):
    """Base class for all integrations."""

    def __init__(
        self,
        name: str,
        oauth2_handler: OAuth2Handler,
        rate_limiter: Optional[RateLimiter] = None,
        retry_handler: Optional[RetryHandler] = None,
    ):
        """Initialize base integration."""
        self.name = name
        self.oauth2_handler = oauth2_handler
        self.rate_limiter = rate_limiter
        self.retry_handler = retry_handler

    @abstractmethod
    async def authenticate(self, code: str) -> bool:
        """Authenticate using authorization code."""
        pass

    @abstractmethod
    async def get_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools for this integration."""
        pass

    @abstractmethod
    async def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a tool from this integration."""
        pass

    async def is_authenticated(self) -> bool:
        """Check if integration is authenticated."""
        return self.oauth2_handler.is_authenticated()

    async def _call_api(
        self,
        method: str,
        url: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Make an API call with rate limiting and retry logic."""
        if self.rate_limiter:
            await self.rate_limiter.acquire()

        if self.retry_handler:
            return await self.retry_handler.with_retry(
                self._make_request,
                method=method,
                url=url,
                **kwargs
            )
        else:
            return await self._make_request(method=method, url=url, **kwargs)

    async def _make_request(
        self,
        method: str,
        url: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Make actual API request."""
        logger.debug(f"Making {method} request to {url}")
        # Implementation in subclasses
        raise NotImplementedError

    def set_token(self, token: Token) -> None:
        """Set authentication token."""
        self.oauth2_handler.set_token(token)

    def get_token(self) -> Optional[Token]:
        """Get current authentication token."""
        return self.oauth2_handler.get_token()
