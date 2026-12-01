"""CRUD behaviour for /posts.

JSONPlaceholder fakes writes: it returns realistic responses but never saves
anything. test_created_post_is_not_persisted records that on purpose, so the
suite documents the API's real behaviour rather than assuming it.
"""
import pytest

from conftest import assert_matches


@pytest.mark.crud
def test_create_post_returns_201_and_echoes_body(api, schema, new_post):
    r = api.post("posts", new_post)
    assert r.status_code == 201
    created = r.json()
    assert {k: created[k] for k in new_post} == new_post
    assert created["id"] == 101  # next id after the 100 seeded posts
    assert_matches(schema("post"), created)


@pytest.mark.crud
def test_created_post_is_not_persisted(api, new_post):
    created_id = api.post("posts", new_post).json()["id"]
    assert api.get(f"posts/{created_id}").status_code == 404


@pytest.mark.crud
def test_put_replaces_whole_post(api, schema):
    replacement = {"id": 1, "title": "Replaced title", "body": "Replaced body", "userId": 1}
    r = api.put("posts/1", replacement)
    assert r.status_code == 200
    assert r.json() == replacement
    assert_matches(schema("post"), r.json())


@pytest.mark.crud
def test_patch_changes_only_given_field(api):
    original = api.get("posts/1").json()
    r = api.patch("posts/1", {"title": "Patched title"})
    assert r.status_code == 200
    assert r.json() == {**original, "title": "Patched title"}


@pytest.mark.crud
def test_delete_post_returns_200_and_empty_body(api):
    r = api.delete("posts/1")
    assert r.status_code == 200
    assert r.json() == {}


@pytest.mark.crud
def test_filter_posts_by_user(api):
    posts = api.get("posts", userId=1).json()
    assert len(posts) == 10
    assert {p["userId"] for p in posts} == {1}


@pytest.mark.crud
def test_nested_comments_match_filtered_comments(api):
    nested = api.get("posts/1/comments").json()
    filtered = api.get("comments", postId=1).json()
    assert nested == filtered
    assert len(nested) == 5
