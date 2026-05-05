"""Retry logic with exponential backoff."""

import asyncio
import logging
from typing import Any, Callable, Optional, Type
from datetime import datetime

logger = logging.getLogger(__name__)


class RetryHandler:
    """Handles retries with exponential backoff."""

    def __init__(
        self,
        max_retries: int = 3,
        backoff_factor: float = 2.0,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        retriable_exceptions: Optional[list] = None,
    ):
        """Initialize retry handler.

        Args:
            max_retries: Maximum number of retry attempts
            backoff_factor: Multiplier for exponential backoff
            initial_delay: Initial delay in seconds
            max_delay: Maximum delay in seconds
            retriable_exceptions: List of exception types to retry on
        """
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.retriable_exceptions = retriable_exceptions or [
            ConnectionError,
            TimeoutError,
            asyncio.TimeoutError,
        ]

    async def with_retry(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Execute function with retry logic.

        Args:
            func: Async function to execute
            *args: Positional arguments for function
            **kwargs: Keyword arguments for function

        Returns:
            Result from function execution

        Raises:
            The last exception if all retries fail
        """
        last_exception = None
        delay = self.initial_delay

        for attempt in range(self.max_retries + 1):
            try:
                logger.debug(f"Executing {func.__name__}, attempt {attempt + 1}/{self.max_retries + 1}")
                result = await func(*args, **kwargs)
                if attempt > 0:
                    logger.info(f"Successfully executed {func.__name__} after {attempt} retries")
                return result
            except Exception as e:
                last_exception = e

                # Check if exception is retriable
                if not any(isinstance(e, exc_type) for exc_type in self.retriable_exceptions):
                    logger.error(f"Non-retriable exception in {func.__name__}: {e}")
                    raise

                if attempt < self.max_retries:
                    logger.warning(
                        f"Attempt {attempt + 1} failed for {func.__name__}: {e}. "
                        f"Retrying in {delay}s..."
                    )
                    await asyncio.sleep(delay)
                    delay = min(delay * self.backoff_factor, self.max_delay)
                else:
                    logger.error(
                        f"All {self.max_retries + 1} attempts failed for {func.__name__}"
                    )

        raise last_exception

    async def with_retry_sync(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Execute synchronous function with retry logic."""
        last_exception = None
        delay = self.initial_delay

        for attempt in range(self.max_retries + 1):
            try:
                logger.debug(f"Executing {func.__name__}, attempt {attempt + 1}/{self.max_retries + 1}")
                result = func(*args, **kwargs)
                if attempt > 0:
                    logger.info(f"Successfully executed {func.__name__} after {attempt} retries")
                return result
            except Exception as e:
                last_exception = e

                if not any(isinstance(e, exc_type) for exc_type in self.retriable_exceptions):
                    logger.error(f"Non-retriable exception in {func.__name__}: {e}")
                    raise

                if attempt < self.max_retries:
                    logger.warning(
                        f"Attempt {attempt + 1} failed for {func.__name__}: {e}. "
                        f"Retrying in {delay}s..."
                    )
                    await asyncio.sleep(delay)
                    delay = min(delay * self.backoff_factor, self.max_delay)
                else:
                    logger.error(
                        f"All {self.max_retries + 1} attempts failed for {func.__name__}"
                    )

        raise last_exception
