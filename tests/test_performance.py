"""Response-time budgets.

Budgets are generous because the API is a shared free service and CI runners
vary. Override with RESPONSE_BUDGET_SECONDS to tighten them locally.
"""
import os

import pytest

BUDGET = float(os.getenv("RESPONSE_BUDGET_SECONDS", "3.0"))


@pytest.mark.performance
@pytest.mark.parametrize("path", ["posts/1", "users", "posts", "comments"])
def test_response_within_budget(api, path):
    r = api.get(path)
    assert r.status_code == 200
    elapsed = r.elapsed.total_seconds()
    assert elapsed < BUDGET, f"{path} took {elapsed:.2f}s (budget {BUDGET}s)"
