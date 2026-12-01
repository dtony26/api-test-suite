import pytest

from conftest import assert_matches


@pytest.mark.contract
@pytest.mark.parametrize("resource,schema_name", [
    ("posts", "post"),
    ("comments", "comment"),
    ("users", "user"),
    ("todos", "todo"),
])
def test_every_item_matches_schema(api, schema, resource, schema_name):
    validator = schema(schema_name)
    for item in api.get(resource).json():
        assert_matches(validator, item)


@pytest.mark.contract
def test_single_post_matches_schema(api, schema):
    r = api.get("posts/1")
    assert r.status_code == 200
    assert_matches(schema("post"), r.json())


@pytest.mark.contract
def test_every_post_belongs_to_an_existing_user(api):
    user_ids = {u["id"] for u in api.get("users").json()}
    orphans = [p["id"] for p in api.get("posts").json() if p["userId"] not in user_ids]
    assert not orphans, f"posts with unknown userId: {orphans}"


@pytest.mark.contract
def test_every_comment_belongs_to_an_existing_post(api):
    post_ids = {p["id"] for p in api.get("posts").json()}
    orphans = [c["id"] for c in api.get("comments").json() if c["postId"] not in post_ids]
    assert not orphans, f"comments with unknown postId: {orphans}"
