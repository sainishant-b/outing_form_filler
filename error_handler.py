# Error Handler and Logging Module
# Purpose: Centralized error handling, logging, and retry logic

"""
This module provides centralized error handling, structured logging,
and retry mechanisms for the College Outing Form Automation System.
"""

import logging
import time
import functools
from typing import Callable, Any, Type, Tuple
from datetime import datetime


# Configure structured logging
def setup_logging(log_level: int = logging.INFO) -> logging.Logger:
    """
    Sets up structured logging with timestamps and component names.
    
    Args:
        log_level: Logging level (default: INFO)
        
    Returns:
        logging.Logger: Configured logger instance
    """
    # Create logger
    logger = logging.getLogger('OutingFormAutomation')
    logger.setLevel(log_level)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    
    # Create formatter with timestamp and component name
    formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - [%(component)s] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    return logger


# Global logger instance
logger = setup_logging()


class LoggerAdapter(logging.LoggerAdapter):
    """
    Custom logger adapter that adds component name to log records.
    """
    def process(self, msg, kwargs):
        # Add component to extra if not present
        if 'extra' not in kwargs:
            kwargs['extra'] = {}
        if 'component' not in kwargs['extra']:
            kwargs['extra']['component'] = self.extra.get('component', 'Unknown')
        return msg, kwargs


def get_component_logger(component_name: str) -> LoggerAdapter:
    """
    Gets a logger for a specific component.
    
    Args:
        component_name: Name of the component (e.g., 'GmailHandler', 'PDFEditor')
        
    Returns:
        LoggerAdapter: Logger with component name attached
    """
    return LoggerAdapter(logger, {'component': component_name})


def retry_with_backoff(
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,),
    logger_name: str = 'RetryHandler'
):
    """
    Decorator that implements retry logic with exponential backoff.
    
    This decorator will retry a function if it raises one of the specified exceptions.
    The delay between retries increases exponentially: initial_delay, initial_delay * backoff_factor,
    initial_delay * backoff_factor^2, etc.
    
    Args:
        max_attempts: Maximum number of attempts (default: 3)
        initial_delay: Initial delay in seconds before first retry (default: 1.0)
        backoff_factor: Multiplier for delay between retries (default: 2.0)
        exceptions: Tuple of exception types to catch and retry (default: all exceptions)
        logger_name: Name for the logger component (default: 'RetryHandler')
        
    Returns:
        Decorated function with retry logic
        
    Example:
        @retry_with_backoff(max_attempts=3, initial_delay=1.0, backoff_factor=2.0)
        def fetch_data():
            # This will retry up to 3 times with delays of 1s, 2s, 4s
            return api.get_data()
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            component_logger = get_component_logger(logger_name)
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    result = func(*args, **kwargs)
                    
                    # Log success if this wasn't the first attempt
                    if attempt > 1:
                        component_logger.info(
                            f"Function '{func.__name__}' succeeded on attempt {attempt}/{max_attempts}"
                        )
                    
                    return result
                    
                except exceptions as e:
                    last_exception = e
                    
                    if attempt < max_attempts:
                        # Calculate delay with exponential backoff
                        delay = initial_delay * (backoff_factor ** (attempt - 1))
                        
                        component_logger.warning(
                            f"Function '{func.__name__}' failed on attempt {attempt}/{max_attempts}: {str(e)}. "
                            f"Retrying in {delay:.1f} seconds..."
                        )
                        
                        time.sleep(delay)
                    else:
                        # Final attempt failed
                        component_logger.error(
                            f"Function '{func.__name__}' failed after {max_attempts} attempts: {str(e)}"
                        )
            
            # All attempts exhausted, raise the last exception
            raise last_exception
        
        return wrapper
    return decorator


def log_function_call(component_name: str):
    """
    Decorator that logs function entry and exit.
    
    Args:
        component_name: Name of the component for logging
        
    Returns:
        Decorated function with entry/exit logging
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            component_logger = get_component_logger(component_name)
            
            # Log function entry
            component_logger.debug(f"Entering function: {func.__name__}")
            
            try:
                result = func(*args, **kwargs)
                
                # Log function exit
                component_logger.debug(f"Exiting function: {func.__name__} (success)")
                
                return result
                
            except Exception as e:
                # Log function exit with error
                component_logger.debug(f"Exiting function: {func.__name__} (error: {type(e).__name__})")
                raise
        
        return wrapper
    return decorator


def format_error_message(error: Exception, context: str = "", actionable_guidance: str = "") -> str:
    """
    Formats an error message with context and actionable guidance.
    
    Args:
        error: The exception that occurred
        context: Additional context about where/when the error occurred
        actionable_guidance: Specific steps the user can take to resolve the issue
        
    Returns:
        str: Formatted error message
    """
    message_parts = []
    
    # Error type and message
    message_parts.append(f"{type(error).__name__}: {str(error)}")
    
    # Context
    if context:
        message_parts.append(f"\nContext: {context}")
    
    # Actionable guidance
    if actionable_guidance:
        message_parts.append(f"\nHow to fix:\n{actionable_guidance}")
    
    return "\n".join(message_parts)


# Export all public functions and classes
__all__ = [
    'setup_logging',
    'get_component_logger',
    'retry_with_backoff',
    'log_function_call',
    'format_error_message',
    'logger'
]
