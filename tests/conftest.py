"""Test configuration and fixtures."""

import pytest
import pytest_asyncio
from unittest.mock import MagicMock, AsyncMock

from mcp_hub.core.config import Settings
from mcp_hub.core.oauth2 import OAuth2Handler, Token
from mcp_hub.core.rate_limit import RateLimiter
from mcp_hub.core.retry import RetryHandler


@pytest.fixture
def mock_settings():
    """Create mock settings for testing."""
    return Settings(
        github_client_id="test_github_id",
        github_client_secret="test_github_secret",
        gmail_client_id="test_gmail_id",
        gmail_client_secret="test_gmail_secret",
        notion_client_id="test_notion_id",
        notion_client_secret="test_notion_secret",
        test_mode=True,
    )


@pytest.fixture
def mock_rate_limiter():
    """Create mock rate limiter."""
    return RateLimiter(requests_per_window=100)


@pytest.fixture
def mock_retry_handler():
    """Create mock retry handler."""
    return RetryHandler(max_retries=3, backoff_factor=2.0)


@pytest.fixture
def mock_token():
    """Create mock OAuth2 token."""
    return Token(
        access_token="test_access_token",
        token_type="Bearer",
        expires_in=3600,
        refresh_token="test_refresh_token",
    )


@pytest.fixture
def mock_github_oauth_handler(mock_token):
    """Create mock GitHub OAuth handler."""
    config = {
        "client_id": "test_github_id",
        "client_secret": "test_github_secret",
        "redirect_uri": "http://localhost:8000/auth/github/callback",
        "auth_url": "https://github.com/login/oauth/authorize",
        "token_url": "https://github.com/login/oauth/access_token",
        "api_base_url": "https://api.github.com",
    }
    handler = OAuth2Handler(config)
    handler.set_token(mock_token)
    return handler


@pytest.fixture
def mock_gmail_oauth_handler(mock_token):
    """Create mock Gmail OAuth handler."""
    config = {
        "client_id": "test_gmail_id",
        "client_secret": "test_gmail_secret",
        "redirect_uri": "http://localhost:8000/auth/gmail/callback",
        "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "api_base_url": "https://www.googleapis.com",
        "scopes": ["https://www.googleapis.com/auth/gmail.readonly"],
    }
    handler = OAuth2Handler(config)
    handler.set_token(mock_token)
    return handler


@pytest.fixture
def mock_notion_oauth_handler(mock_token):
    """Create mock Notion OAuth handler."""
    config = {
        "client_id": "test_notion_id",
        "client_secret": "test_notion_secret",
        "redirect_uri": "http://localhost:8000/auth/notion/callback",
        "auth_url": "https://api.notion.com/v1/oauth/authorize",
        "token_url": "https://api.notion.com/v1/oauth/token",
        "api_base_url": "https://api.notion.com",
    }
    handler = OAuth2Handler(config)
    handler.set_token(mock_token)
    return handler
