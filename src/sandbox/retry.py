"""Retry decorator with exponential backoff."""
import functools
import time
from typing import Callable, TypeVar, Any


F = TypeVar('F', bound=Callable[..., Any])


def retry(
    attempts: int = 3,
    base_delay: float = 0.1,
    exceptions: tuple = (Exception,)
) -> Callable[[F], F]:
    """
    Decorator that retries a function on failure with exponential backoff.
    
    Args:
        attempts: Maximum number of attempts (default: 3)
        base_delay: Base delay in seconds (default: 0.1)
        exceptions: Tuple of exception types to catch (default: (Exception,))
    
    Returns:
        Decorated function that retries on failure
    
    Raises:
        The last exception raised if all attempts are exhausted
    
    Example:
        @retry(attempts=5, base_delay=0.5, exceptions=(ValueError, TypeError))
        def flaky_function():
            # This will retry up to 5 times on ValueError or TypeError
            pass
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            
            for attempt in range(attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    # Don't sleep after the last attempt
                    if attempt < attempts - 1:
                        delay = base_delay * (2 ** attempt)
                        time.sleep(delay)
            
            # Re-raise the last exception if all attempts failed
            if last_exception is not None:
                raise last_exception
        
        return wrapper  # type: ignore
    
    return decorator
