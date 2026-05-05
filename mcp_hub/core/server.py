"""Main MCP Hub Server."""

import logging
import json
from typing import Any, Dict, List, Optional
from mcp_hub.core.config import Settings
from mcp_hub.core.oauth2 import OAuth2Handler
from mcp_hub.core.rate_limit import RateLimiter
from mcp_hub.core.retry import RetryHandler
from mcp_hub.integrations import GitHubIntegration, GmailIntegration, NotionIntegration


logger = logging.getLogger(__name__)


class MCPHubServer:
    """Main MCP Hub Server orchestrating all integrations."""

    def __init__(self, settings: Optional[Settings] = None):
        """Initialize MCP Hub Server.

        Args:
            settings: Configuration settings. If None, loads from environment.
        """
        self.settings = settings or Settings()
        self._setup_logging()

        # Initialize shared handlers
        self.rate_limiter = RateLimiter(
            requests_per_window=self.settings.rate_limit_requests,
            window_size_seconds=self.settings.rate_limit_window_seconds,
        )
        self.retry_handler = RetryHandler(
            max_retries=self.settings.max_retries,
            backoff_factor=self.settings.retry_backoff_factor,
        )

        # Initialize integrations
        self.github: Optional[GitHubIntegration] = None
        self.gmail: Optional[GmailIntegration] = None
        self.notion: Optional[NotionIntegration] = None

        self._initialize_integrations()
        logger.info("MCP Hub Server initialized successfully")

    def _setup_logging(self):
        """Setup logging configuration."""
        log_level = getattr(logging, self.settings.log_level.upper(), logging.INFO)
        logging.basicConfig(
            level=log_level,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )

    def _initialize_integrations(self):
        """Initialize all integrations."""
        # GitHub
        github_oauth = OAuth2Handler(self.settings.get_github_oauth_config())
        self.github = GitHubIntegration(
            oauth2_handler=github_oauth,
            rate_limiter=self.rate_limiter,
            retry_handler=self.retry_handler,
        )
        logger.debug("GitHub integration initialized")

        # Gmail
        gmail_oauth = OAuth2Handler(self.settings.get_gmail_oauth_config())
        self.gmail = GmailIntegration(
            oauth2_handler=gmail_oauth,
            rate_limiter=self.rate_limiter,
            retry_handler=self.retry_handler,
        )
        logger.debug("Gmail integration initialized")

        # Notion
        notion_oauth = OAuth2Handler(self.settings.get_notion_oauth_config())
        self.notion = NotionIntegration(
            oauth2_handler=notion_oauth,
            rate_limiter=self.rate_limiter,
            retry_handler=self.retry_handler,
        )
        logger.debug("Notion integration initialized")

    async def get_tools(self) -> List[Dict[str, Any]]:
        """Get all available tools from all integrations."""
        tools = []

        # Get tools from each integration
        if self.github and await self.github.is_authenticated():
            github_tools = await self.github.get_tools()
            tools.extend([{**tool, "integration": "github"} for tool in github_tools])

        if self.gmail and await self.gmail.is_authenticated():
            gmail_tools = await self.gmail.get_tools()
            tools.extend([{**tool, "integration": "gmail"} for tool in gmail_tools])

        if self.notion and await self.notion.is_authenticated():
            notion_tools = await self.notion.get_tools()
            tools.extend([{**tool, "integration": "notion"} for tool in notion_tools])

        return tools

    async def execute_tool(
        self,
        integration: str,
        tool_name: str,
        **kwargs
    ) -> Any:
        """Execute a tool from a specific integration.

        Args:
            integration: Integration name (github, gmail, notion)
            tool_name: Tool to execute
            **kwargs: Tool arguments

        Returns:
            Tool execution result
        """
        if integration == "github":
            if not self.github:
                raise ValueError("GitHub integration not initialized")
            return await self.github.execute_tool(tool_name, **kwargs)
        elif integration == "gmail":
            if not self.gmail:
                raise ValueError("Gmail integration not initialized")
            return await self.gmail.execute_tool(tool_name, **kwargs)
        elif integration == "notion":
            if not self.notion:
                raise ValueError("Notion integration not initialized")
            return await self.notion.execute_tool(tool_name, **kwargs)
        else:
            raise ValueError(f"Unknown integration: {integration}")

    async def authenticate_github(self, code: str) -> bool:
        """Authenticate GitHub integration."""
        if not self.github:
            return False
        return await self.github.authenticate(code)

    async def authenticate_gmail(self, code: str) -> bool:
        """Authenticate Gmail integration."""
        if not self.gmail:
            return False
        return await self.gmail.authenticate(code)

    async def authenticate_notion(self, code: str) -> bool:
        """Authenticate Notion integration."""
        if not self.notion:
            return False
        return await self.notion.authenticate(code)

    def get_github_auth_url(self) -> str:
        """Get GitHub authorization URL."""
        if not self.github:
            raise ValueError("GitHub integration not initialized")
        return self.github.oauth2_handler.get_authorization_url()

    def get_gmail_auth_url(self) -> str:
        """Get Gmail authorization URL."""
        if not self.gmail:
            raise ValueError("Gmail integration not initialized")
        return self.gmail.oauth2_handler.get_authorization_url()

    def get_notion_auth_url(self) -> str:
        """Get Notion authorization URL."""
        if not self.notion:
            raise ValueError("Notion integration not initialized")
        return self.notion.oauth2_handler.get_authorization_url()

    def get_status(self) -> Dict[str, Any]:
        """Get server status and authentication status."""
        return {
            "server": "ready",
            "integrations": {
                "github": {
                    "authenticated": self.github.oauth2_handler.is_authenticated() if self.github else False,
                },
                "gmail": {
                    "authenticated": self.gmail.oauth2_handler.is_authenticated() if self.gmail else False,
                },
                "notion": {
                    "authenticated": self.notion.oauth2_handler.is_authenticated() if self.notion else False,
                },
            },
            "settings": {
                "rate_limit": f"{self.settings.rate_limit_requests} requests per {self.settings.rate_limit_window_seconds}s",
                "max_retries": self.settings.max_retries,
                "retry_backoff": self.settings.retry_backoff_factor,
            },
        }
