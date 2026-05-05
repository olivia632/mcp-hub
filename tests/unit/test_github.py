"""Unit tests for GitHub integration."""

import pytest
from unittest.mock import AsyncMock, patch
from mcp_hub.integrations.github import GitHubIntegration


@pytest.mark.unit
class TestGitHubIntegration:
    """Tests for GitHub integration."""

    def test_github_integration_initialization(self, mock_github_oauth_handler):
        """Test GitHub integration initialization."""
        integration = GitHubIntegration(oauth2_handler=mock_github_oauth_handler)
        
        assert integration.name == "github"
        assert integration.api_base_url == "https://api.github.com"

    @pytest.mark.asyncio
    async def test_get_tools(self, mock_github_oauth_handler):
        """Test get_tools returns correct tools."""
        integration = GitHubIntegration(oauth2_handler=mock_github_oauth_handler)
        
        tools = await integration.get_tools()
        
        assert len(tools) > 0
        tool_names = [tool["name"] for tool in tools]
        assert "get_user" in tool_names
        assert "list_repos" in tool_names
        assert "get_repo" in tool_names
        assert "list_issues" in tool_names
        assert "create_issue" in tool_names

    @pytest.mark.asyncio
    async def test_authenticate_success(self, mock_github_oauth_handler):
        """Test successful authentication."""
        integration = GitHubIntegration(oauth2_handler=mock_github_oauth_handler)
        
        with patch.object(
            mock_github_oauth_handler,
            'exchange_code_for_token',
            new_callable=AsyncMock,
            return_value=None
        ):
            # Already authenticated in fixture, so this should be true
            assert await integration.is_authenticated()

    @pytest.mark.asyncio
    async def test_execute_tool_get_user(self, mock_github_oauth_handler):
        """Test execute_tool for get_user."""
        integration = GitHubIntegration(oauth2_handler=mock_github_oauth_handler)
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value={"login": "testuser", "id": 123}
        ):
            result = await integration.execute_tool("get_user")
            
            assert result["login"] == "testuser"
            assert result["id"] == 123

    @pytest.mark.asyncio
    async def test_execute_tool_list_repos(self, mock_github_oauth_handler):
        """Test execute_tool for list_repos."""
        integration = GitHubIntegration(oauth2_handler=mock_github_oauth_handler)
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=[{"name": "repo1"}, {"name": "repo2"}]
        ):
            result = await integration.execute_tool("list_repos", per_page=30)
            
            assert len(result) == 2
            assert result[0]["name"] == "repo1"

    @pytest.mark.asyncio
    async def test_execute_tool_unknown(self, mock_github_oauth_handler):
        """Test execute_tool with unknown tool."""
        integration = GitHubIntegration(oauth2_handler=mock_github_oauth_handler)
        
        with pytest.raises(ValueError):
            await integration.execute_tool("unknown_tool")

    @pytest.mark.asyncio
    async def test_list_issues(self, mock_github_oauth_handler):
        """Test list_issues method."""
        integration = GitHubIntegration(oauth2_handler=mock_github_oauth_handler)
        
        expected_response = [
            {"id": 1, "title": "Issue 1"},
            {"id": 2, "title": "Issue 2"},
        ]
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.list_issues(
                owner="testuser",
                repo="testrepo",
                state="open"
            )
            
            assert result == expected_response

    @pytest.mark.asyncio
    async def test_create_issue(self, mock_github_oauth_handler):
        """Test create_issue method."""
        integration = GitHubIntegration(oauth2_handler=mock_github_oauth_handler)
        
        expected_response = {
            "id": 123,
            "title": "New Issue",
            "body": "Issue description"
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.create_issue(
                owner="testuser",
                repo="testrepo",
                title="New Issue",
                body="Issue description"
            )
            
            assert result["title"] == "New Issue"
