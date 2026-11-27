import time
from functools import wraps

from openai import (
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
    InternalServerError,
)

from src.config import config


def retry(func):
    """
    Retry decorator for OpenAI API calls.

    Retries on:
    - Rate Limit
    - Timeout
    - Connection Error
    - Internal Server Error
    """

    # Preserve the original function's metadata
    @wraps(func)
    def wrapper(*args, **kwargs):

        # Read maximum retry attempts from config
        max_retries = config.RETRY["max_retries"]

        # Read the initial waiting time between retries
        base_delay = config.RETRY["base_delay"]

        # Check whether exponential backoff is enabled
        exponential_backoff = config.RETRY["exponential_backoff"]

        # Retry the function for the configured number of attempts
        for attempt in range(max_retries):

            try:
                # Execute the original function
                return func(*args, **kwargs)

            # Catch common OpenAI API-related exceptions
            except (
                RateLimitError,
                APITimeoutError,
                APIConnectionError,
                InternalServerError,
            ) as e:

                # If this is the last retry, raise the exception
                if attempt == max_retries - 1:
                    raise e

                # Increase the delay after every retry if enabled
                if exponential_backoff:
                    sleep_time = base_delay * (2 ** attempt)

                # Otherwise, use the same delay every time
                else:
                    sleep_time = base_delay

                # Display retry information to the user
                print(
                    f"[Retry {attempt + 1}/{max_retries}] "
                    f"{type(e).__name__}. "
                    f"Retrying in {sleep_time} seconds..."
                )

                # Wait before making the next retry
                time.sleep(sleep_time)

    # Return the wrapped function with retry capability
    return wrapper