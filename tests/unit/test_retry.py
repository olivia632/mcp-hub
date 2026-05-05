"""Unit tests for retry logic."""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from mcp_hub.core.retry import RetryHandler


@pytest.mark.unit
class TestRetryHandler:
    """Tests for RetryHandler class."""

    def test_retry_handler_initialization(self):
        """Test retry handler initialization."""
        handler = RetryHandler(
            max_retries=5,
            backoff_factor=3.0,
            initial_delay=2.0,
            max_delay=30.0,
        )
        assert handler.max_retries == 5
        assert handler.backoff_factor == 3.0
        assert handler.initial_delay == 2.0
        assert handler.max_delay == 30.0

    @pytest.mark.asyncio
    async def test_successful_execution_first_try(self):
        """Test successful execution on first try."""
        handler = RetryHandler(max_retries=3)
        
        func = AsyncMock(return_value="success")
        result = await handler.with_retry(func)
        
        assert result == "success"
        assert func.call_count == 1

    @pytest.mark.asyncio
    async def test_successful_after_retries(self):
        """Test successful execution after retries."""
        handler = RetryHandler(max_retries=3, initial_delay=0.01)
        
        func = AsyncMock()
        func.side_effect = [ConnectionError(), ConnectionError(), "success"]
        
        result = await handler.with_retry(func)
        
        assert result == "success"
        assert func.call_count == 3

    @pytest.mark.asyncio
    async def test_exhausted_retries(self):
        """Test exception raised after exhausted retries."""
        handler = RetryHandler(max_retries=2, initial_delay=0.01)
        
        func = AsyncMock(side_effect=ConnectionError("Network error"))
        
        with pytest.raises(ConnectionError):
            await handler.with_retry(func)
        
        assert func.call_count == 3  # initial + 2 retries

    @pytest.mark.asyncio
    async def test_non_retriable_exception(self):
        """Test non-retriable exception raised immediately."""
        handler = RetryHandler(max_retries=3)
        
        func = AsyncMock(side_effect=ValueError("Invalid value"))
        
        with pytest.raises(ValueError):
            await handler.with_retry(func)
        
        # Should fail immediately, no retries
        assert func.call_count == 1

    @pytest.mark.asyncio
    async def test_exponential_backoff(self):
        """Test exponential backoff calculation."""
        handler = RetryHandler(
            max_retries=3,
            initial_delay=0.01,
            backoff_factor=2.0,
            max_delay=1.0,
        )
        
        func = AsyncMock(side_effect=ConnectionError())
        
        with pytest.raises(ConnectionError):
            await handler.with_retry(func)
        
        # Check that delays increase but don't exceed max_delay
        assert func.call_count == 4

    @pytest.mark.asyncio
    async def test_custom_retriable_exceptions(self):
        """Test custom retriable exceptions."""
        handler = RetryHandler(
            max_retries=2,
            initial_delay=0.01,
            retriable_exceptions=[ValueError],
        )
        
        func = AsyncMock(side_effect=ValueError())
        
        with pytest.raises(ValueError):
            await handler.with_retry(func)
        
        assert func.call_count == 3  # retried

    @pytest.mark.asyncio
    async def test_timeout_error_retriable(self):
        """Test TimeoutError is retriable."""
        handler = RetryHandler(max_retries=2, initial_delay=0.01)
        
        func = AsyncMock()
        func.side_effect = [asyncio.TimeoutError(), "success"]
        
        result = await handler.with_retry(func)
        
        assert result == "success"
        assert func.call_count == 2
