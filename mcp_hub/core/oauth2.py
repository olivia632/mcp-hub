"""OAuth2 authentication handler."""

import json
import time
from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict
import httpx


@dataclass
class Token:
    """OAuth2 token data."""

    access_token: str
    token_type: str = "Bearer"
    expires_in: Optional[int] = None
    refresh_token: Optional[str] = None
    scope: Optional[str] = None
    created_at: float = None

    def __post_init__(self):
        """Set creation timestamp if not provided."""
        if self.created_at is None:
            self.created_at = time.time()

    def is_expired(self) -> bool:
        """Check if token has expired."""
        if not self.expires_in:
            return False
        return time.time() > (self.created_at + self.expires_in - 300)  # 5 min buffer

    def to_dict(self) -> Dict[str, Any]:
        """Convert token to dictionary."""
        return asdict(self)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Token":
        """Create token from dictionary."""
        return Token(**data)


class OAuth2Handler:
    """Handles OAuth2 authentication flow."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize OAuth2 handler with configuration."""
        self.client_id = config["client_id"]
        self.client_secret = config["client_secret"]
        self.redirect_uri = config["redirect_uri"]
        self.auth_url = config["auth_url"]
        self.token_url = config["token_url"]
        self.scopes = config.get("scopes", [])
        self._token: Optional[Token] = None

    def get_authorization_url(self) -> str:
        """Generate authorization URL for user consent."""
        scopes_str = " ".join(self.scopes) if self.scopes else ""
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": scopes_str,
        }
        param_str = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{self.auth_url}?{param_str}"

    async def exchange_code_for_token(self, code: str) -> Token:
        """Exchange authorization code for access token."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.token_url,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code,
                    "redirect_uri": self.redirect_uri,
                    "grant_type": "authorization_code",
                },
                headers={"Accept": "application/json"},
            )
            response.raise_for_status()
            token_data = response.json()
            self._token = Token(**token_data)
            return self._token

    async def refresh_token(self, refresh_token: str) -> Token:
        """Refresh access token using refresh token."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.token_url,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token",
                },
                headers={"Accept": "application/json"},
            )
            response.raise_for_status()
            token_data = response.json()
            self._token = Token(**token_data)
            return self._token

    def get_token(self) -> Optional[Token]:
        """Get current token."""
        return self._token

    def set_token(self, token: Token) -> None:
        """Set current token."""
        self._token = token

    def is_authenticated(self) -> bool:
        """Check if authenticated and token is valid."""
        return self._token is not None and not self._token.is_expired()

    def get_authorization_header(self) -> Dict[str, str]:
        """Get authorization header for API requests."""
        if not self.is_authenticated():
            raise ValueError("Not authenticated. Token missing or expired.")
        return {"Authorization": f"{self._token.token_type} {self._token.access_token}"}
