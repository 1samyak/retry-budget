# Retry Budget

When a transient timeout is worth another attempt, the surrounding loop should say which errors it retries, how many attempts it permits and how long each backoff may be. This small synchronous helper keeps those decisions explicit and leaves the final exception unchanged.

```sh
python retry.py
# retry after 0.10s
# retry after 0.20s
# success
```

Use the Python API for a real operation:

```python
from retry import RetryPolicy, call_with_retry

result = call_with_retry(
    lambda: "ok",
    retry_on=(TimeoutError,),
    policy=RetryPolicy(attempts=3, delay=0.25, max_delay=1),
)
assert result == "ok"
```

Attempts include the initial call and are capped at 100. Delay is capped by `max_delay`; subsequent delays use the configured multiplier. Only the explicit nonempty tuple of exception types is caught. For deterministic tests, inject a `sleeper` function instead of actual sleeping. Unsupported policy values and invalid retry exception types raise ValueError.

Use retries only for idempotent operations, or when repeated side effects are otherwise safe. This is not a timeout manager or wall-clock deadline: the caller must bound each attempt. Jitter, asynchronous calls and server retry headers are outside scope.

Python 3.10+, no package installation. The demo returns success once its synthetic operation succeeds; it is not a production retry command.

```sh
python -m unittest -v
```

MIT licensed.
