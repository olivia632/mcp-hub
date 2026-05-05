"""Unit tests for Notion integration."""

import pytest
from unittest.mock import AsyncMock, patch
from mcp_hub.integrations.notion import NotionIntegration


@pytest.mark.unit
class TestNotionIntegration:
    """Tests for Notion integration."""

    def test_notion_integration_initialization(self, mock_notion_oauth_handler):
        """Test Notion integration initialization."""
        integration = NotionIntegration(oauth2_handler=mock_notion_oauth_handler)
        
        assert integration.name == "notion"
        assert integration.api_base_url == "https://api.notion.com/v1"

    @pytest.mark.asyncio
    async def test_get_tools(self, mock_notion_oauth_handler):
        """Test get_tools returns correct tools."""
        integration = NotionIntegration(oauth2_handler=mock_notion_oauth_handler)
        
        tools = await integration.get_tools()
        
        assert len(tools) > 0
        tool_names = [tool["name"] for tool in tools]
        assert "search" in tool_names
        assert "get_page" in tool_names
        assert "get_database" in tool_names
        assert "query_database" in tool_names
        assert "create_page" in tool_names

    @pytest.mark.asyncio
    async def test_authenticate_success(self, mock_notion_oauth_handler):
        """Test successful authentication."""
        integration = NotionIntegration(oauth2_handler=mock_notion_oauth_handler)
        
        # Already authenticated in fixture
        assert await integration.is_authenticated()

    @pytest.mark.asyncio
    async def test_execute_tool_search(self, mock_notion_oauth_handler):
        """Test execute_tool for search."""
        integration = NotionIntegration(oauth2_handler=mock_notion_oauth_handler)
        
        expected_response = {
            "results": [
                {"id": "page-1", "object": "page"},
                {"id": "db-1", "object": "database"},
            ],
            "next_cursor": None,
            "has_more": False,
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.execute_tool("search", query="test")
            
            assert len(result["results"]) == 2

    @pytest.mark.asyncio
    async def test_execute_tool_get_page(self, mock_notion_oauth_handler):
        """Test execute_tool for get_page."""
        integration = NotionIntegration(oauth2_handler=mock_notion_oauth_handler)
        
        expected_response = {
            "id": "page-1",
            "object": "page",
            "properties": {},
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.execute_tool("get_page", page_id="page-1")
            
            assert result["id"] == "page-1"
            assert result["object"] == "page"

    @pytest.mark.asyncio
    async def test_execute_tool_query_database(self, mock_notion_oauth_handler):
        """Test execute_tool for query_database."""
        integration = NotionIntegration(oauth2_handler=mock_notion_oauth_handler)
        
        expected_response = {
            "results": [
                {"id": "page-1", "object": "page"},
            ],
            "next_cursor": None,
            "has_more": False,
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.execute_tool(
                "query_database",
                database_id="db-1",
                page_size=10
            )
            
            assert len(result["results"]) == 1

    @pytest.mark.asyncio
    async def test_execute_tool_create_page(self, mock_notion_oauth_handler):
        """Test execute_tool for create_page."""
        integration = NotionIntegration(oauth2_handler=mock_notion_oauth_handler)
        
        expected_response = {
            "id": "new-page-1",
            "object": "page",
            "created_time": "2024-01-01T00:00:00.000Z",
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.execute_tool(
                "create_page",
                parent_id="parent-1",
                properties={"title": {"title": [{"text": {"content": "New Page"}}]}}
            )
            
            assert result["object"] == "page"

    @pytest.mark.asyncio
    async def test_update_page(self, mock_notion_oauth_handler):
        """Test update_page method."""
        integration = NotionIntegration(oauth2_handler=mock_notion_oauth_handler)
        
        expected_response = {
            "id": "page-1",
            "object": "page",
            "last_edited_time": "2024-01-02T00:00:00.000Z",
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.update_page(
                page_id="page-1",
                properties={"Name": {"title": [{"text": {"content": "Updated"}}]}}
            )
            
            assert result["id"] == "page-1"
