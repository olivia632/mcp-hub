"""Rate limiting implementation."""

import asyncio
import time
from typing import Dict


class RateLimiter:
    """Token bucket rate limiter."""

    def __init__(self, requests_per_window: int, window_size_seconds: int = 60):
        """Initialize rate limiter.

        Args:
            requests_per_window: Number of requests allowed per window
            window_size_seconds: Size of time window in seconds
        """
        self.requests_per_window = requests_per_window
        self.window_size_seconds = window_size_seconds
        self.tokens: Dict[str, list] = {}

    async def acquire(self, key: str = "default") -> None:
        """Acquire a token. Blocks if no tokens available."""
        if key not in self.tokens:
            self.tokens[key] = []

        while True:
            now = time.time()
            # Remove old timestamps outside the window
            self.tokens[key] = [
                ts for ts in self.tokens[key]
                if now - ts < self.window_size_seconds
            ]

            if len(self.tokens[key]) < self.requests_per_window:
                self.tokens[key].append(now)
                return

            # Calculate wait time
            oldest_request = self.tokens[key][0]
            wait_time = self.window_size_seconds - (now - oldest_request) + 0.01
            await asyncio.sleep(wait_time)

    def reset(self) -> None:
        """Reset all rate limit counters."""
        self.tokens.clear()

    def get_usage(self, key: str = "default") -> Dict[str, int]:
        """Get current rate limit usage."""
        if key not in self.tokens:
            return {"used": 0, "remaining": self.requests_per_window, "limit": self.requests_per_window}

        now = time.time()
        self.tokens[key] = [
            ts for ts in self.tokens[key]
            if now - ts < self.window_size_seconds
        ]

        used = len(self.tokens[key])
        return {
            "used": used,
            "remaining": self.requests_per_window - used,
            "limit": self.requests_per_window,
        }
