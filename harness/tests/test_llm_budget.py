from unittest.mock import patch

import pytest

import llm
from config import MAX_RETRIES


class RateLimitErrorForTest(Exception):
    pass


def test_retry_attempts_are_capped():
    """A repeatedly failing request must stop after the configured retry budget."""
    attempts = 0

    def always_rate_limited():
        nonlocal attempts
        attempts += 1
        raise RateLimitErrorForTest("rate limited")

    with patch("llm.time.sleep"):
        with pytest.raises(RuntimeError, match="excessive max retries"):
            llm.with_retry(always_rate_limited, llm.RecoveryState())

    assert attempts == MAX_RETRIES
