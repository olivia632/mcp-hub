"""GitHub integration for MCP Hub."""

import logging
from typing import Any, Dict, List, Optional
import httpx

from mcp_hub.core.base import BaseIntegration
from mcp_hub.core.oauth2 import OAuth2Handler, Token
from mcp_hub.core.rate_limit import RateLimiter
from mcp_hub.core.retry import RetryHandler


logger = logging.getLogger(__name__)


class GitHubIntegration(BaseIntegration):
    """GitHub integration providing repository and issues management."""

    def __init__(
        self,
        oauth2_handler: OAuth2Handler,
        rate_limiter: Optional[RateLimiter] = None,
        retry_handler: Optional[RetryHandler] = None,
    ):
        """Initialize GitHub integration."""
        super().__init__(
            name="github",
            oauth2_handler=oauth2_handler,
            rate_limiter=rate_limiter,
            retry_handler=retry_handler,
        )
        self.api_base_url = "https://api.github.com"

    async def authenticate(self, code: str) -> bool:
        """Authenticate using GitHub authorization code."""
        try:
            token = await self.oauth2_handler.exchange_code_for_token(code)
            logger.info("GitHub authentication successful")
            return True
        except Exception as e:
            logger.error(f"GitHub authentication failed: {e}")
            return False

    async def get_tools(self) -> List[Dict[str, Any]]:
        """Get list of available GitHub tools."""
        return [
            {
                "name": "get_user",
                "description": "Get authenticated user information",
                "inputSchema": {
                    "type": "object",
                    "properties": {},
                },
            },
            {
                "name": "list_repos",
                "description": "List all repositories for the authenticated user",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "per_page": {
                            "type": "integer",
                            "description": "Number of repos per page",
                            "default": 30,
                        },
                    },
                },
            },
            {
                "name": "get_repo",
                "description": "Get details about a specific repository",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "owner": {"type": "string", "description": "Repository owner"},
                        "repo": {"type": "string", "description": "Repository name"},
                    },
                    "required": ["owner", "repo"],
                },
            },
            {
                "name": "list_issues",
                "description": "List issues in a repository",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "owner": {"type": "string", "description": "Repository owner"},
                        "repo": {"type": "string", "description": "Repository name"},
                        "state": {
                            "type": "string",
                            "enum": ["open", "closed", "all"],
                            "default": "open",
                        },
                        "per_page": {
                            "type": "integer",
                            "description": "Number of issues per page",
                            "default": 30,
                        },
                    },
                    "required": ["owner", "repo"],
                },
            },
            {
                "name": "create_issue",
                "description": "Create a new issue in a repository",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "owner": {"type": "string", "description": "Repository owner"},
                        "repo": {"type": "string", "description": "Repository name"},
                        "title": {"type": "string", "description": "Issue title"},
                        "body": {"type": "string", "description": "Issue description"},
                    },
                    "required": ["owner", "repo", "title"],
                },
            },
            {
                "name": "list_gists",
                "description": "List user's gists",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "per_page": {
                            "type": "integer",
                            "description": "Number of gists per page",
                            "default": 30,
                        },
                    },
                },
            },
        ]

    async def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a GitHub tool."""
        if tool_name == "get_user":
            return await self.get_user()
        elif tool_name == "list_repos":
            return await self.list_repos(per_page=kwargs.get("per_page", 30))
        elif tool_name == "get_repo":
            return await self.get_repo(
                owner=kwargs["owner"],
                repo=kwargs["repo"]
            )
        elif tool_name == "list_issues":
            return await self.list_issues(
                owner=kwargs["owner"],
                repo=kwargs["repo"],
                state=kwargs.get("state", "open"),
                per_page=kwargs.get("per_page", 30),
            )
        elif tool_name == "create_issue":
            return await self.create_issue(
                owner=kwargs["owner"],
                repo=kwargs["repo"],
                title=kwargs["title"],
                body=kwargs.get("body", ""),
            )
        elif tool_name == "list_gists":
            return await self.list_gists(per_page=kwargs.get("per_page", 30))
        else:
            raise ValueError(f"Unknown tool: {tool_name}")

    async def _make_request(
        self,
        method: str,
        url: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Make GitHub API request."""
        headers = self.oauth2_handler.get_authorization_header()
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"

        async with httpx.AsyncClient() as client:
            response = await client.request(
                method,
                url,
                headers=headers,
                **kwargs
            )
            response.raise_for_status()
            return response.json()

    async def get_user(self) -> Dict[str, Any]:
        """Get authenticated user information."""
        return await self._call_api("GET", f"{self.api_base_url}/user")

    async def list_repos(self, per_page: int = 30) -> List[Dict[str, Any]]:
        """List user repositories."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/user/repos",
            params={"per_page": per_page},
        )

    async def get_repo(self, owner: str, repo: str) -> Dict[str, Any]:
        """Get repository details."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/repos/{owner}/{repo}",
        )

    async def list_issues(
        self,
        owner: str,
        repo: str,
        state: str = "open",
        per_page: int = 30,
    ) -> List[Dict[str, Any]]:
        """List repository issues."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/repos/{owner}/{repo}/issues",
            params={"state": state, "per_page": per_page},
        )

    async def create_issue(
        self,
        owner: str,
        repo: str,
        title: str,
        body: str = "",
    ) -> Dict[str, Any]:
        """Create a new issue."""
        return await self._call_api(
            "POST",
            f"{self.api_base_url}/repos/{owner}/{repo}/issues",
            json={"title": title, "body": body},
        )

    async def list_gists(self, per_page: int = 30) -> List[Dict[str, Any]]:
        """List user gists."""
        return await self._call_api(
            "GET",
            f"{self.api_base_url}/gists",
            params={"per_page": per_page},
        )
