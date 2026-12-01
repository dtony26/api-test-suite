import json
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from api.client import ApiClient  # noqa: E402

SCHEMA_DIR = ROOT / "schemas"


@pytest.fixture(scope="session")
def api():
    client = ApiClient()
    yield client
    client.close()


@pytest.fixture(scope="session")
def schema():
    """Return a validator for a schema by name, e.g. schema('post')."""
    cache = {}

    def load(name):
        if name not in cache:
            data = json.loads((SCHEMA_DIR / f"{name}.json").read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(data)
            cache[name] = Draft202012Validator(data)
        return cache[name]

    return load


def assert_matches(validator, instance):
    """Fail with every schema error listed, not just the first."""
    errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.path))
    assert not errors, "\n".join(f"{list(e.path)}: {e.message}" for e in errors)


@pytest.fixture
def new_post():
    return {"title": "Sprint 3 retro notes", "body": "Keep daily updates; fix CI flake.", "userId": 1}
