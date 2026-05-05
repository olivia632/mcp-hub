"""Configuration management for MCP Hub."""

from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # GitHub OAuth2
    github_client_id: str = Field(..., alias="GITHUB_CLIENT_ID")
    github_client_secret: str = Field(..., alias="GITHUB_CLIENT_SECRET")
    github_redirect_uri: str = Field(
        default="http://localhost:8000/auth/github/callback",
        alias="GITHUB_REDIRECT_URI"
    )

    # Gmail OAuth2
    gmail_client_id: str = Field(..., alias="GMAIL_CLIENT_ID")
    gmail_client_secret: str = Field(..., alias="GMAIL_CLIENT_SECRET")
    gmail_redirect_uri: str = Field(
        default="http://localhost:8000/auth/gmail/callback",
        alias="GMAIL_REDIRECT_URI"
    )

    # Notion OAuth2
    notion_client_id: str = Field(..., alias="NOTION_CLIENT_ID")
    notion_client_secret: str = Field(..., alias="NOTION_CLIENT_SECRET")
    notion_redirect_uri: str = Field(
        default="http://localhost:8000/auth/notion/callback",
        alias="NOTION_REDIRECT_URI"
    )

    # Server Configuration
    server_host: str = Field(default="0.0.0.0", alias="SERVER_HOST")
    server_port: int = Field(default=8000, alias="SERVER_PORT")
    debug: bool = Field(default=False, alias="DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # Rate Limiting
    rate_limit_requests: int = Field(default=100, alias="RATE_LIMIT_REQUESTS")
    rate_limit_window_seconds: int = Field(default=60, alias="RATE_LIMIT_WINDOW_SECONDS")

    # Retry Logic
    max_retries: int = Field(default=3, alias="MAX_RETRIES")
    retry_backoff_factor: float = Field(default=2.0, alias="RETRY_BACKOFF_FACTOR")

    # Testing
    test_mode: bool = Field(default=False, alias="TEST_MODE")

    class Config:
        env_file = ".env"
        case_sensitive = False

    def get_github_oauth_config(self) -> dict:
        """Get GitHub OAuth configuration."""
        return {
            "client_id": self.github_client_id,
            "client_secret": self.github_client_secret,
            "redirect_uri": self.github_redirect_uri,
            "auth_url": "https://github.com/login/oauth/authorize",
            "token_url": "https://github.com/login/oauth/access_token",
            "api_base_url": "https://api.github.com",
        }

    def get_gmail_oauth_config(self) -> dict:
        """Get Gmail OAuth configuration."""
        return {
            "client_id": self.gmail_client_id,
            "client_secret": self.gmail_client_secret,
            "redirect_uri": self.gmail_redirect_uri,
            "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
            "token_url": "https://oauth2.googleapis.com/token",
            "api_base_url": "https://www.googleapis.com",
            "scopes": ["https://www.googleapis.com/auth/gmail.readonly"],
        }

    def get_notion_oauth_config(self) -> dict:
        """Get Notion OAuth configuration."""
        return {
            "client_id": self.notion_client_id,
            "client_secret": self.notion_client_secret,
            "redirect_uri": self.notion_redirect_uri,
            "auth_url": "https://api.notion.com/v1/oauth/authorize",
            "token_url": "https://api.notion.com/v1/oauth/token",
            "api_base_url": "https://api.notion.com",
        }
