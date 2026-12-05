"""Stateful Circuit Breaker, Bulkhead, and Retry Budget primitives (Section 19)."""
from __future__ import annotations

import threading
import time
from collections import deque
from typing import Callable, TypeVar

T = TypeVar("T")


class CircuitOpenError(RuntimeError):
    """Raised when an outbound adapter circuit breaker is OPEN."""


class BulkheadFullError(RuntimeError):
    """Raised when an outbound adapter bulkhead reaches concurrency limit."""


class RetryBudgetExceededError(RuntimeError):
    """Raised when an outbound adapter exceeds its retry budget within the window."""


class CircuitBreaker:
    """Stateful CLOSED -> OPEN -> HALF_OPEN circuit breaker for outbound adapters."""

    def __init__(self, name: str = "default", failure_threshold: int = 2, recovery_timeout_seconds: float = 30.0) -> None:
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout_seconds = recovery_timeout_seconds
        self._state = "CLOSED"
        self._failure_count = 0
        self._opened_at: float | None = None
        self._lock = threading.Lock()

    @property
    def state(self) -> str:
        with self._lock:
            if self._state == "OPEN" and self._opened_at is not None:
                if (time.monotonic() - self._opened_at) >= self.recovery_timeout_seconds:
                    self._state = "HALF_OPEN"
            return self._state

    def record_success(self) -> None:
        with self._lock:
            self._failure_count = 0
            self._opened_at = None
            self._state = "CLOSED"

    def record_failure(self) -> None:
        with self._lock:
            self._failure_count += 1
            if self._failure_count >= self.failure_threshold or self._state == "HALF_OPEN":
                self._state = "OPEN"
                self._opened_at = time.monotonic()

    def call(self, fn: Callable[..., T], *args: object, **kwargs: object) -> T:
        if self.state == "OPEN":
            raise CircuitOpenError(f"Circuit breaker '{self.name}' is OPEN")
        try:
            res = fn(*args, **kwargs)
            self.record_success()
            return res
        except Exception:
            self.record_failure()
            raise


class Bulkhead:
    """Bounded concurrency isolator so one slow adapter never starves others."""

    def __init__(self, name: str = "default", max_concurrent: int = 4) -> None:
        self.name = name
        self.max_concurrent = max_concurrent
        self._sem = threading.BoundedSemaphore(max_concurrent)

    def call(self, fn: Callable[..., T], *args: object, **kwargs: object) -> T:
        acquired = self._sem.acquire(blocking=False)
        if not acquired:
            raise BulkheadFullError(f"Bulkhead '{self.name}' saturated (max={self.max_concurrent})")
        try:
            return fn(*args, **kwargs)
        finally:
            self._sem.release()


class RetryBudget:
    """Sliding-window retry cap preventing retry amplification from platform polling."""

    def __init__(self, max_retries: int = 2, window_seconds: float = 60.0) -> None:
        self.max_retries = max_retries
        self.window_seconds = window_seconds
        self._timestamps: deque[float] = deque()
        self._lock = threading.Lock()

    def allow_retry(self) -> bool:
        now = time.monotonic()
        with self._lock:
            while self._timestamps and (now - self._timestamps[0]) > self.window_seconds:
                self._timestamps.popleft()
            if len(self._timestamps) >= self.max_retries:
                return False
            self._timestamps.append(now)
            return True

    def consume_or_raise(self) -> None:
        if not self.allow_retry():
            raise RetryBudgetExceededError(f"Retry budget exceeded ({self.max_retries} in {self.window_seconds}s)")
