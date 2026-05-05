"""Unit tests for OAuth2 handler."""

import pytest
import time
from mcp_hub.core.oauth2 import Token, OAuth2Handler


class TestToken:
    """Tests for Token class."""

    def test_token_creation(self):
        """Test token creation."""
        token = Token(
            access_token="test_token",
            token_type="Bearer",
            expires_in=3600,
        )
        assert token.access_token == "test_token"
        assert token.token_type == "Bearer"
        assert token.expires_in == 3600

    def test_token_is_not_expired(self):
        """Test token expiration check when not expired."""
        token = Token(
            access_token="test_token",
            token_type="Bearer",
            expires_in=3600,
        )
        assert not token.is_expired()

    def test_token_is_expired(self):
        """Test token expiration check when expired."""
        token = Token(
            access_token="test_token",
            token_type="Bearer",
            expires_in=1,
            created_at=time.time() - 3600,
        )
        assert token.is_expired()

    def test_token_to_dict(self):
        """Test token conversion to dict."""
        token = Token(
            access_token="test_token",
            token_type="Bearer",
            expires_in=3600,
            refresh_token="test_refresh",
        )
        token_dict = token.to_dict()
        assert token_dict["access_token"] == "test_token"
        assert token_dict["token_type"] == "Bearer"

    def test_token_from_dict(self):
        """Test token creation from dict."""
        token_dict = {
            "access_token": "test_token",
            "token_type": "Bearer",
            "expires_in": 3600,
            "refresh_token": "test_refresh",
            "created_at": time.time(),
        }
        token = Token.from_dict(token_dict)
        assert token.access_token == "test_token"
        assert token.token_type == "Bearer"


class TestOAuth2Handler:
    """Tests for OAuth2Handler class."""

    def test_handler_initialization(self):
        """Test OAuth2Handler initialization."""
        config = {
            "client_id": "test_id",
            "client_secret": "test_secret",
            "redirect_uri": "http://localhost:8000/callback",
            "auth_url": "https://example.com/auth",
            "token_url": "https://example.com/token",
        }
        handler = OAuth2Handler(config)
        assert handler.client_id == "test_id"
        assert handler.client_secret == "test_secret"

    def test_get_authorization_url(self, mock_github_oauth_handler):
        """Test authorization URL generation."""
        url = mock_github_oauth_handler.get_authorization_url()
        assert "client_id=test_github_id" in url
        assert "redirect_uri=" in url
        assert "response_type=code" in url

    def test_is_authenticated_with_valid_token(self, mock_github_oauth_handler, mock_token):
        """Test is_authenticated with valid token."""
        assert mock_github_oauth_handler.is_authenticated()

    def test_is_authenticated_without_token(self):
        """Test is_authenticated without token."""
        config = {
            "client_id": "test_id",
            "client_secret": "test_secret",
            "redirect_uri": "http://localhost:8000/callback",
            "auth_url": "https://example.com/auth",
            "token_url": "https://example.com/token",
        }
        handler = OAuth2Handler(config)
        assert not handler.is_authenticated()

    def test_get_authorization_header(self, mock_github_oauth_handler):
        """Test authorization header generation."""
        header = mock_github_oauth_handler.get_authorization_header()
        assert "Authorization" in header
        assert header["Authorization"].startswith("Bearer ")

    def test_get_authorization_header_no_token(self):
        """Test authorization header raises without token."""
        config = {
            "client_id": "test_id",
            "client_secret": "test_secret",
            "redirect_uri": "http://localhost:8000/callback",
            "auth_url": "https://example.com/auth",
            "token_url": "https://example.com/token",
        }
        handler = OAuth2Handler(config)
        with pytest.raises(ValueError):
            handler.get_authorization_header()

    def test_set_and_get_token(self, mock_github_oauth_handler, mock_token):
        """Test setting and getting token."""
        new_token = Token(
            access_token="new_token",
            token_type="Bearer",
            expires_in=7200,
        )
        mock_github_oauth_handler.set_token(new_token)
        retrieved = mock_github_oauth_handler.get_token()
        assert retrieved.access_token == "new_token"
