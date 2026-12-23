# Retry Budget

A small sync Python helper for bounded retry attempts and capped exponential backoff. Retry only declared transient exception types, preserve the final exception, and inject a test sleeper to avoid real delays.

    python retry.py
    python -m unittest -v

Example:

    from retry import RetryPolicy, call_with_retry
    result = call_with_retry(
        lambda: "ok",
        retry_on=(TimeoutError,),
        policy=RetryPolicy(attempts=3, delay=0.25, max_delay=1),
    )
    assert result == "ok"

Use only with idempotent operations or where repeated effects are otherwise safe. This is not a timeout manager: the caller must bound the duration of each attempt separately. It does not add jitter, enforce server retry headers, or provide asynchronous support.

Python 3.10+. MIT licensed.
