"""Unit tests for rate limiting."""

import pytest
import asyncio
import time
from mcp_hub.core.rate_limit import RateLimiter


@pytest.mark.unit
class TestRateLimiter:
    """Tests for RateLimiter class."""

    def test_rate_limiter_initialization(self):
        """Test rate limiter initialization."""
        limiter = RateLimiter(requests_per_window=10, window_size_seconds=60)
        assert limiter.requests_per_window == 10
        assert limiter.window_size_seconds == 60

    @pytest.mark.asyncio
    async def test_acquire_token(self):
        """Test acquiring tokens."""
        limiter = RateLimiter(requests_per_window=5, window_size_seconds=1)
        
        # Should acquire 5 tokens without blocking
        for _ in range(5):
            await limiter.acquire()
        
        usage = limiter.get_usage()
        assert usage["used"] == 5
        assert usage["remaining"] == 0

    @pytest.mark.asyncio
    async def test_rate_limit_blocking(self):
        """Test rate limit blocks when limit reached."""
        limiter = RateLimiter(requests_per_window=2, window_size_seconds=2)
        
        # Acquire 2 tokens
        await limiter.acquire()
        await limiter.acquire()
        
        # Third request should block briefly
        start = time.time()
        await asyncio.wait_for(limiter.acquire(), timeout=3)
        elapsed = time.time() - start
        
        # Should have waited at least some time
        assert elapsed > 0.5

    def test_get_usage(self):
        """Test get usage method."""
        limiter = RateLimiter(requests_per_window=10, window_size_seconds=60)
        
        usage = limiter.get_usage()
        assert usage["used"] == 0
        assert usage["remaining"] == 10
        assert usage["limit"] == 10

    def test_reset(self):
        """Test reset method."""
        limiter = RateLimiter(requests_per_window=10, window_size_seconds=60)
        limiter.tokens["default"] = [time.time()]
        
        limiter.reset()
        assert len(limiter.tokens) == 0

    @pytest.mark.asyncio
    async def test_multiple_keys(self):
        """Test rate limiting with multiple keys."""
        limiter = RateLimiter(requests_per_window=2, window_size_seconds=60)
        
        await limiter.acquire("user1")
        await limiter.acquire("user2")
        
        usage1 = limiter.get_usage("user1")
        usage2 = limiter.get_usage("user2")
        
        assert usage1["used"] == 1
        assert usage2["used"] == 1
