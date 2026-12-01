import pytest

# Resource -> number of records JSONPlaceholder documents for it.
RESOURCES = {
    "posts": 100,
    "comments": 500,
    "albums": 100,
    "photos": 5000,
    "todos": 200,
    "users": 10,
}


@pytest.mark.smoke
@pytest.mark.parametrize("resource", RESOURCES)
def test_resource_list_returns_200_json(api, resource):
    r = api.get(resource)
    assert r.status_code == 200
    assert r.headers["Content-Type"].startswith("application/json")
    assert isinstance(r.json(), list)


@pytest.mark.smoke
@pytest.mark.parametrize("resource,expected", RESOURCES.items())
def test_resource_list_has_documented_count(api, resource, expected):
    assert len(api.get(resource).json()) == expected


@pytest.mark.smoke
@pytest.mark.parametrize("resource", RESOURCES)
def test_ids_are_unique_and_sequential(api, resource):
    ids = [item["id"] for item in api.get(resource).json()]
    assert ids == list(range(1, len(ids) + 1))
