"""Unit tests for Gmail integration."""

import pytest
from unittest.mock import AsyncMock, patch
from mcp_hub.integrations.gmail import GmailIntegration


@pytest.mark.unit
class TestGmailIntegration:
    """Tests for Gmail integration."""

    def test_gmail_integration_initialization(self, mock_gmail_oauth_handler):
        """Test Gmail integration initialization."""
        integration = GmailIntegration(oauth2_handler=mock_gmail_oauth_handler)
        
        assert integration.name == "gmail"
        assert integration.api_base_url == "https://www.googleapis.com/gmail/v1"

    @pytest.mark.asyncio
    async def test_get_tools(self, mock_gmail_oauth_handler):
        """Test get_tools returns correct tools."""
        integration = GmailIntegration(oauth2_handler=mock_gmail_oauth_handler)
        
        tools = await integration.get_tools()
        
        assert len(tools) > 0
        tool_names = [tool["name"] for tool in tools]
        assert "get_profile" in tool_names
        assert "list_messages" in tool_names
        assert "get_message" in tool_names
        assert "list_labels" in tool_names
        assert "search_messages" in tool_names

    @pytest.mark.asyncio
    async def test_authenticate_success(self, mock_gmail_oauth_handler):
        """Test successful authentication."""
        integration = GmailIntegration(oauth2_handler=mock_gmail_oauth_handler)
        
        # Already authenticated in fixture
        assert await integration.is_authenticated()

    @pytest.mark.asyncio
    async def test_execute_tool_get_profile(self, mock_gmail_oauth_handler):
        """Test execute_tool for get_profile."""
        integration = GmailIntegration(oauth2_handler=mock_gmail_oauth_handler)
        
        expected_response = {
            "emailAddress": "test@gmail.com",
            "messagesTotal": 100,
            "messagesUnread": 5,
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.execute_tool("get_profile")
            
            assert result["emailAddress"] == "test@gmail.com"

    @pytest.mark.asyncio
    async def test_execute_tool_list_messages(self, mock_gmail_oauth_handler):
        """Test execute_tool for list_messages."""
        integration = GmailIntegration(oauth2_handler=mock_gmail_oauth_handler)
        
        expected_response = {
            "messages": [
                {"id": "1", "threadId": "1"},
                {"id": "2", "threadId": "2"},
            ],
            "resultSizeEstimate": 10,
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.execute_tool(
                "list_messages",
                max_results=10
            )
            
            assert len(result["messages"]) == 2

    @pytest.mark.asyncio
    async def test_execute_tool_search_messages(self, mock_gmail_oauth_handler):
        """Test execute_tool for search_messages."""
        integration = GmailIntegration(oauth2_handler=mock_gmail_oauth_handler)
        
        expected_response = {
            "messages": [{"id": "1"}],
            "resultSizeEstimate": 1,
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.execute_tool(
                "search_messages",
                query="from:test@example.com"
            )
            
            assert result["resultSizeEstimate"] == 1

    @pytest.mark.asyncio
    async def test_list_labels(self, mock_gmail_oauth_handler):
        """Test list_labels method."""
        integration = GmailIntegration(oauth2_handler=mock_gmail_oauth_handler)
        
        expected_response = {
            "labels": [
                {"id": "INBOX", "name": "INBOX"},
                {"id": "SENT", "name": "SENT"},
            ]
        }
        
        with patch.object(
            integration,
            '_call_api',
            new_callable=AsyncMock,
            return_value=expected_response
        ):
            result = await integration.list_labels()
            
            assert len(result["labels"]) == 2
