"""Unit tests for MCP Hub Server."""

import pytest
from unittest.mock import patch, AsyncMock
from mcp_hub.core.server import MCPHubServer
from mcp_hub.core.config import Settings


@pytest.mark.unit
class TestMCPHubServer:
    """Tests for MCPHubServer class."""

    def test_server_initialization(self, mock_settings):
        """Test server initialization."""
        server = MCPHubServer(settings=mock_settings)
        
        assert server.github is not None
        assert server.gmail is not None
        assert server.notion is not None
        assert server.rate_limiter is not None
        assert server.retry_handler is not None

    def test_server_status(self, mock_settings):
        """Test get_status method."""
        server = MCPHubServer(settings=mock_settings)
        
        status = server.get_status()
        
        assert status["server"] == "ready"
        assert "integrations" in status
        assert "github" in status["integrations"]
        assert "gmail" in status["integrations"]
        assert "notion" in status["integrations"]

    @pytest.mark.asyncio
    async def test_get_tools_empty(self, mock_settings):
        """Test get_tools with no authenticated integrations."""
        server = MCPHubServer(settings=mock_settings)
        
        tools = await server.get_tools()
        
        # No tools should be returned since integrations aren't authenticated
        assert tools == []

    @pytest.mark.asyncio
    async def test_execute_tool_github(self, mock_settings):
        """Test execute_tool for GitHub."""
        server = MCPHubServer(settings=mock_settings)
        
        # Mock the GitHub integration
        with patch.object(
            server.github,
            'execute_tool',
            new_callable=AsyncMock,
            return_value={"login": "testuser"}
        ):
            result = await server.execute_tool("github", "get_user")
            
            assert result["login"] == "testuser"

    @pytest.mark.asyncio
    async def test_execute_tool_gmail(self, mock_settings):
        """Test execute_tool for Gmail."""
        server = MCPHubServer(settings=mock_settings)
        
        with patch.object(
            server.gmail,
            'execute_tool',
            new_callable=AsyncMock,
            return_value={"emailAddress": "test@gmail.com"}
        ):
            result = await server.execute_tool("gmail", "get_profile")
            
            assert result["emailAddress"] == "test@gmail.com"

    @pytest.mark.asyncio
    async def test_execute_tool_notion(self, mock_settings):
        """Test execute_tool for Notion."""
        server = MCPHubServer(settings=mock_settings)
        
        with patch.object(
            server.notion,
            'execute_tool',
            new_callable=AsyncMock,
            return_value={"results": []}
        ):
            result = await server.execute_tool("notion", "search")
            
            assert result["results"] == []

    @pytest.mark.asyncio
    async def test_execute_tool_unknown_integration(self, mock_settings):
        """Test execute_tool with unknown integration."""
        server = MCPHubServer(settings=mock_settings)
        
        with pytest.raises(ValueError):
            await server.execute_tool("unknown", "some_tool")

    @pytest.mark.asyncio
    async def test_authenticate_github(self, mock_settings):
        """Test GitHub authentication."""
        server = MCPHubServer(settings=mock_settings)
        
        with patch.object(
            server.github,
            'authenticate',
            new_callable=AsyncMock,
            return_value=True
        ):
            result = await server.authenticate_github("test_code")
            
            assert result is True

    @pytest.mark.asyncio
    async def test_authenticate_gmail(self, mock_settings):
        """Test Gmail authentication."""
        server = MCPHubServer(settings=mock_settings)
        
        with patch.object(
            server.gmail,
            'authenticate',
            new_callable=AsyncMock,
            return_value=True
        ):
            result = await server.authenticate_gmail("test_code")
            
            assert result is True

    @pytest.mark.asyncio
    async def test_authenticate_notion(self, mock_settings):
        """Test Notion authentication."""
        server = MCPHubServer(settings=mock_settings)
        
        with patch.object(
            server.notion,
            'authenticate',
            new_callable=AsyncMock,
            return_value=True
        ):
            result = await server.authenticate_notion("test_code")
            
            assert result is True

    def test_get_github_auth_url(self, mock_settings):
        """Test get_github_auth_url method."""
        server = MCPHubServer(settings=mock_settings)
        
        url = server.get_github_auth_url()
        
        assert "github.com" in url or "client_id" in url

    def test_get_gmail_auth_url(self, mock_settings):
        """Test get_gmail_auth_url method."""
        server = MCPHubServer(settings=mock_settings)
        
        url = server.get_gmail_auth_url()
        
        assert "accounts.google.com" in url or "client_id" in url

    def test_get_notion_auth_url(self, mock_settings):
        """Test get_notion_auth_url method."""
        server = MCPHubServer(settings=mock_settings)
        
        url = server.get_notion_auth_url()
        
        assert "notion.com" in url or "client_id" in url
