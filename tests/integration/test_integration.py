"""Integration tests for MCP Hub."""

import pytest
from unittest.mock import AsyncMock, patch
from mcp_hub.core.server import MCPHubServer
from mcp_hub.core.config import Settings


@pytest.mark.integration
class TestMCPHubIntegration:
    """Integration tests for MCP Hub."""

    def test_server_full_initialization(self, mock_settings):
        """Test full server initialization."""
        server = MCPHubServer(settings=mock_settings)
        
        # Check all integrations are initialized
        assert server.github is not None
        assert server.gmail is not None
        assert server.notion is not None
        
        # Check handlers are initialized
        assert server.rate_limiter is not None
        assert server.retry_handler is not None

    @pytest.mark.asyncio
    async def test_multiple_tool_executions(self, mock_settings):
        """Test executing tools from multiple integrations."""
        server = MCPHubServer(settings=mock_settings)
        
        with patch.object(
            server.github,
            'execute_tool',
            new_callable=AsyncMock,
            return_value={"login": "testuser"}
        ), patch.object(
            server.gmail,
            'execute_tool',
            new_callable=AsyncMock,
            return_value={"emailAddress": "test@gmail.com"}
        ), patch.object(
            server.notion,
            'execute_tool',
            new_callable=AsyncMock,
            return_value={"results": []}
        ):
            # Execute tools from different integrations
            github_result = await server.execute_tool("github", "get_user")
            gmail_result = await server.execute_tool("gmail", "get_profile")
            notion_result = await server.execute_tool("notion", "search")
            
            assert github_result["login"] == "testuser"
            assert gmail_result["emailAddress"] == "test@gmail.com"
            assert notion_result["results"] == []

    @pytest.mark.asyncio
    async def test_rate_limiting_with_multiple_requests(self, mock_settings):
        """Test rate limiting with multiple concurrent requests."""
        server = MCPHubServer(
            settings=Settings(
                github_client_id="test",
                github_client_secret="test",
                gmail_client_id="test",
                gmail_client_secret="test",
                notion_client_id="test",
                notion_client_secret="test",
                rate_limit_requests=2,
                rate_limit_window_seconds=1,
            )
        )
        
        # Both requests should succeed without blocking
        await server.rate_limiter.acquire()
        await server.rate_limiter.acquire()
        
        usage = server.rate_limiter.get_usage()
        assert usage["remaining"] == 0

    def test_status_includes_all_integrations(self, mock_settings):
        """Test that status includes all integrations."""
        server = MCPHubServer(settings=mock_settings)
        
        status = server.get_status()
        
        assert "github" in status["integrations"]
        assert "gmail" in status["integrations"]
        assert "notion" in status["integrations"]
        assert "settings" in status
        assert "rate_limit" in status["settings"]
        assert "max_retries" in status["settings"]
