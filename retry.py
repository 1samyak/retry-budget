"""Bounded retry helper with exponential backoff and injectable sleeping."""
from dataclasses import dataclass
import math
import time


@dataclass(frozen=True)
class RetryPolicy:
    attempts: int = 3
    delay: float = 0.1
    multiplier: float = 2.0
    max_delay: float = 2.0

    def __post_init__(self):
        if isinstance(self.attempts, bool) or not isinstance(self.attempts, int) or not 1 <= self.attempts <= 100:
            raise ValueError("attempts must be an integer from 1 to 100")
        if not all(math.isfinite(n) and n >= 0 for n in (self.delay, self.multiplier, self.max_delay)):
            raise ValueError("delay settings must be finite nonnegative numbers")
        if self.multiplier < 1:
            raise ValueError("multiplier must be at least 1")


def call_with_retry(operation, *, retry_on, policy=RetryPolicy(), sleeper=time.sleep):
    """Retry only explicit transient exception types, and propagate final error."""
    if not isinstance(retry_on, tuple) or not retry_on or not all(
        isinstance(t, type) and issubclass(t, Exception) for t in retry_on
    ):
        raise ValueError("retry_on must be a nonempty tuple of Exception subclasses")
    delay = min(policy.delay, policy.max_delay)
    for i in range(policy.attempts):
        try:
            return operation()
        except retry_on:
            if i + 1 == policy.attempts:
                raise
            sleeper(delay)
            delay = min(delay * policy.multiplier, policy.max_delay)


if __name__ == "__main__":
    remaining = iter([False, False, True])

    def demo():
        if not next(remaining):
            raise TimeoutError("synthetic transient error")
        return "success"

    print(call_with_retry(demo, retry_on=(TimeoutError,), sleeper=lambda delay: print(f"retry after {delay:.2f}s")))
