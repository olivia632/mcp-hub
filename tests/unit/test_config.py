"""Unit tests for configuration."""

import pytest
from mcp_hub.core.config import Settings


@pytest.mark.unit
class TestSettings:
    """Tests for Settings class."""

    def test_settings_initialization(self, mock_settings):
        """Test settings initialization."""
        assert mock_settings.github_client_id == "test_github_id"
        assert mock_settings.gmail_client_id == "test_gmail_id"
        assert mock_settings.notion_client_id == "test_notion_id"

    def test_get_github_oauth_config(self, mock_settings):
        """Test get_github_oauth_config method."""
        config = mock_settings.get_github_oauth_config()
        
        assert config["client_id"] == "test_github_id"
        assert config["client_secret"] == "test_github_secret"
        assert config["auth_url"] == "https://github.com/login/oauth/authorize"
        assert config["token_url"] == "https://github.com/login/oauth/access_token"

    def test_get_gmail_oauth_config(self, mock_settings):
        """Test get_gmail_oauth_config method."""
        config = mock_settings.get_gmail_oauth_config()
        
        assert config["client_id"] == "test_gmail_id"
        assert config["client_secret"] == "test_gmail_secret"
        assert config["auth_url"] == "https://accounts.google.com/o/oauth2/v2/auth"
        assert "scopes" in config

    def test_get_notion_oauth_config(self, mock_settings):
        """Test get_notion_oauth_config method."""
        config = mock_settings.get_notion_oauth_config()
        
        assert config["client_id"] == "test_notion_id"
        assert config["client_secret"] == "test_notion_secret"
        assert config["auth_url"] == "https://api.notion.com/v1/oauth/authorize"

    def test_rate_limit_settings(self, mock_settings):
        """Test rate limit settings."""
        assert mock_settings.rate_limit_requests >= 0
        assert mock_settings.rate_limit_window_seconds > 0

    def test_retry_settings(self, mock_settings):
        """Test retry settings."""
        assert mock_settings.max_retries >= 0
        assert mock_settings.retry_backoff_factor > 0
