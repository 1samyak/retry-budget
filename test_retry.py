import unittest
from retry import RetryPolicy, call_with_retry

class RetryTests(unittest.TestCase):
    def test_success_first_try(self):
        waits = []
        self.assertEqual(call_with_retry(lambda: 7, retry_on=(TimeoutError,), sleeper=waits.append), 7)
        self.assertEqual(waits, [])

    def test_backoff_and_cap(self):
        events = iter([False, False, False, True])
        waits = []

        def operation():
            if not next(events):
                raise TimeoutError
            return "ok"

        result = call_with_retry(operation, retry_on=(TimeoutError,),
                                 policy=RetryPolicy(4, 1, 2, 2), sleeper=waits.append)
        self.assertEqual(result, "ok")
        self.assertEqual(waits, [1, 2, 2])

    def test_exhaustion(self):
        calls = []

        def fail():
            calls.append(1)
            raise TimeoutError("last")

        with self.assertRaisesRegex(TimeoutError, "last"):
            call_with_retry(fail, retry_on=(TimeoutError,), sleeper=lambda _: None)
        self.assertEqual(len(calls), 3)

    def test_nonretryable(self):
        waits = []

        def fail():
            raise ValueError("fatal")

        with self.assertRaises(ValueError):
            call_with_retry(fail, retry_on=(TimeoutError,), sleeper=waits.append)
        self.assertEqual(waits, [])

    def test_invalid_policy(self):
        for opts in ({"attempts": 0}, {"delay": float("nan")}, {"multiplier": 0.5}):
            with self.subTest(opts=opts), self.assertRaises(ValueError):
                RetryPolicy(**opts)

    def test_bad_exception_types(self):
        with self.assertRaises(ValueError):
            call_with_retry(lambda: 1, retry_on=(KeyboardInterrupt,))

if __name__ == "__main__":
    unittest.main()
