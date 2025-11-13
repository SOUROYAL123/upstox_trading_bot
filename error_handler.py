#!/usr/bin/env python3
"""
🛡️ ADVANCED ERROR HANDLING & RECOVERY SYSTEM
Implements circuit breaker pattern, retry logic, and error recovery
Provides comprehensive error tracking and notifications
"""

import logging
import time
import requests
from typing import Callable, Any, Optional, TypeVar, Coroutine
from functools import wraps
from enum import Enum
from datetime import datetime, timedelta
from dataclasses import dataclass
from config_manager import config

logger = logging.getLogger(__name__)

# ============================================================================
# ERROR CLASSES
# ============================================================================

class TradingBotException(Exception):
    """Base exception for trading bot"""
    pass

class APIException(TradingBotException):
    """API communication error"""
    pass

class AuthenticationException(APIException):
    """Authentication/token error"""
    pass

class RateLimitException(APIException):
    """API rate limit exceeded"""
    pass

class DataException(TradingBotException):
    """Data validation/processing error"""
    pass

class ExecutionException(TradingBotException):
    """Trade execution error"""
    pass

class CircuitBreakerOpen(TradingBotException):
    """Circuit breaker is open"""
    pass

# ============================================================================
# CIRCUIT BREAKER PATTERN
# ============================================================================

class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"         # Too many failures, rejecting calls
    HALF_OPEN = "half_open"  # Testing if service is back

@dataclass
class CircuitBreakerConfig:
    """Circuit breaker configuration"""
    failure_threshold: int = 5  # Failures before opening
    success_threshold: int = 2  # Successes before closing
    timeout_seconds: int = 60   # How long to stay open

class CircuitBreaker:
    """Circuit breaker implementation"""

    def __init__(self, name: str, config: CircuitBreakerConfig):
        """
        Initialize circuit breaker

        Args:
            name: Name of the breaker
            config: CircuitBreakerConfig instance
        """
        self.name = name
        self.config = config
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection"""
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                logger.info(f"🔌 Circuit breaker '{self.name}' entering HALF_OPEN state")
            else:
                raise CircuitBreakerOpen(
                    f"Circuit breaker '{self.name}' is OPEN. "
                    f"Retrying in {self._time_until_retry():.0f}s"
                )

        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise

    def _on_success(self):
        """Handle successful call"""
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.config.success_threshold:
                self.state = CircuitState.CLOSED
                self.failure_count = 0
                self.success_count = 0
                logger.info(f"✅ Circuit breaker '{self.name}' is now CLOSED")
        elif self.state == CircuitState.CLOSED:
            self.failure_count = max(0, self.failure_count - 1)

    def _on_failure(self):
        """Handle failed call"""
        self.failure_count += 1
        self.last_failure_time = datetime.now()

        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.OPEN
            logger.warning(f"❌ Circuit breaker '{self.name}' reopening after failed test")
        elif self.failure_count >= self.config.failure_threshold:
            self.state = CircuitState.OPEN
            logger.error(
                f"🔴 Circuit breaker '{self.name}' is now OPEN "
                f"({self.failure_count} failures)"
            )

    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset"""
        if not self.last_failure_time:
            return True
        elapsed = (datetime.now() - self.last_failure_time).total_seconds()
        return elapsed >= self.config.timeout_seconds

    def _time_until_retry(self) -> float:
        """Get seconds until retry is possible"""
        if not self.last_failure_time:
            return 0
        elapsed = (datetime.now() - self.last_failure_time).total_seconds()
        remaining = self.config.timeout_seconds - elapsed
        return max(0, remaining)

    def get_state(self) -> str:
        """Get current state"""
        return self.state.value

# ============================================================================
# RETRY DECORATOR WITH EXPONENTIAL BACKOFF
# ============================================================================

def retry_with_backoff(
    max_retries: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    max_delay: float = 32.0,
    exceptions: tuple = (Exception,)
):
    """
    Decorator for automatic retry with exponential backoff

    Args:
        max_retries: Maximum number of retry attempts
        initial_delay: Initial delay in seconds
        backoff_factor: Multiplier for delay after each retry
        max_delay: Maximum delay between retries
        exceptions: Tuple of exceptions to catch and retry on
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            delay = initial_delay
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e

                    if attempt < max_retries:
                        logger.warning(
                            f"⚠️  {func.__name__} failed (attempt {attempt + 1}/{max_retries + 1}): {e}. "
                            f"Retrying in {delay:.1f}s..."
                        )
                        time.sleep(delay)
                        delay = min(delay * backoff_factor, max_delay)
                    else:
                        logger.error(
                            f"❌ {func.__name__} failed after {max_retries + 1} attempts: {e}"
                        )

            raise last_exception or Exception(f"Failed after {max_retries + 1} attempts")

        return wrapper
    return decorator

# ============================================================================
# RATE LIMITER
# ============================================================================

class RateLimiter:
    """Token bucket rate limiter"""

    def __init__(self, rate: int = 100, period: float = 60.0):
        """
        Initialize rate limiter

        Args:
            rate: Number of requests allowed
            period: Time period in seconds
        """
        self.rate = rate
        self.period = period
        self.tokens = rate
        self.last_update = time.time()

    def acquire(self, tokens: int = 1) -> bool:
        """Try to acquire tokens"""
        now = time.time()
        elapsed = now - self.last_update

        # Add tokens based on elapsed time
        self.tokens = min(
            self.rate,
            self.tokens + (elapsed * self.rate / self.period)
        )
        self.last_update = now

        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False

    def get_wait_time(self, tokens: int = 1) -> float:
        """Get wait time until tokens available"""
        if self.acquire(tokens):
            return 0
        return (tokens - self.tokens) * (self.period / self.rate)

# ============================================================================
# ERROR TRACKER
# ============================================================================

@dataclass
class ErrorRecord:
    """Error tracking record"""
    timestamp: datetime
    error_type: str
    error_message: str
    error_code: Optional[int]
    context: dict
    resolved: bool = False

class ErrorTracker:
    """Track and analyze errors"""

    def __init__(self, max_records: int = 1000):
        """Initialize error tracker"""
        self.max_records = max_records
        self.errors: list[ErrorRecord] = []

    def record_error(
        self,
        error: Exception,
        error_type: Optional[str] = None,
        error_code: Optional[int] = None,
        context: Optional[dict] = None
    ):
        """Record an error"""
        record = ErrorRecord(
            timestamp=datetime.now(),
            error_type=error_type or type(error).__name__,
            error_message=str(error),
            error_code=error_code,
            context=context or {}
        )
        self.errors.append(record)

        # Keep only recent errors
        if len(self.errors) > self.max_records:
            self.errors = self.errors[-self.max_records:]

        logger.error(f"Error recorded: {record.error_type} - {record.error_message}")

    def get_error_summary(self) -> dict:
        """Get summary of recent errors"""
        if not self.errors:
            return {}

        # Group by error type
        error_groups = {}
        for error in self.errors:
            error_type = error.error_type
            if error_type not in error_groups:
                error_groups[error_type] = {"count": 0, "latest": None}
            error_groups[error_type]["count"] += 1
            error_groups[error_type]["latest"] = error.timestamp

        return error_groups

    def clear_errors(self):
        """Clear error history"""
        self.errors.clear()
        logger.info("Error history cleared")

# ============================================================================
# GLOBAL INSTANCES
# ============================================================================

# Initialize circuit breakers
api_circuit_breaker = CircuitBreaker(
    "API",
    CircuitBreakerConfig(failure_threshold=5, timeout_seconds=60)
)

order_circuit_breaker = CircuitBreaker(
    "ORDER_EXECUTION",
    CircuitBreakerConfig(failure_threshold=3, timeout_seconds=120)
)

# Initialize rate limiter
rate_limiter = RateLimiter(
    rate=config.security.api_rate_limit,
    period=60.0
)

# Initialize error tracker
error_tracker = ErrorTracker()


if __name__ == "__main__":
    """Test error handling system"""
    print("\n🛡️  ERROR HANDLING SYSTEM TEST")
    print("=" * 80)

    # Test circuit breaker
    print("\n1️⃣  Testing Circuit Breaker...")
    def failing_function():
        raise Exception("Test error")

    breaker = CircuitBreaker("test", CircuitBreakerConfig(failure_threshold=2))
    for i in range(5):
        try:
            breaker.call(failing_function)
        except Exception as e:
            print(f"   Attempt {i+1}: {type(e).__name__} - {e}")

    print(f"   Final state: {breaker.get_state()}")

    # Test retry decorator
    print("\n2️⃣  Testing Retry Decorator...")
    call_count = 0

    @retry_with_backoff(max_retries=2, initial_delay=0.1)
    def flaky_function():
        global call_count
        call_count += 1
        if call_count < 3:
            raise Exception(f"Attempt {call_count} failed")
        return "Success!"

    try:
        result = flaky_function()
        print(f"   Result: {result}")
        print(f"   Succeeded after {call_count} attempts")
    except Exception as e:
        print(f"   Failed: {e}")

    # Test rate limiter
    print("\n3️⃣  Testing Rate Limiter...")
    limiter = RateLimiter(rate=3, period=1.0)
    for i in range(5):
        if limiter.acquire():
            print(f"   Request {i+1}: Allowed ✅")
        else:
            wait_time = limiter.get_wait_time()
            print(f"   Request {i+1}: Throttled ⏳ (wait {wait_time:.2f}s)")

    print("\n" + "=" * 80)
