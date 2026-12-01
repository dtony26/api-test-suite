import pytest


@pytest.mark.negative
@pytest.mark.parametrize("path", ["posts/0", "posts/101", "posts/99999", "users/11", "todos/-1"])
def test_missing_resource_returns_404(api, path):
    r = api.get(path)
    assert r.status_code == 404
    assert r.json() == {}


@pytest.mark.negative
@pytest.mark.parametrize("path", ["posts/abc", "posts/1.5", "posts/%20"])
def test_non_numeric_id_returns_404(api, path):
    assert api.get(path).status_code == 404


@pytest.mark.negative
def test_unknown_route_returns_404(api):
    assert api.get("not-a-real-resource").status_code == 404


@pytest.mark.negative
def test_filter_with_no_matches_returns_empty_list(api):
    r = api.get("posts", userId=999)
    assert r.status_code == 200
    assert r.json() == []


@pytest.mark.negative
def test_put_missing_post_returns_404(api):
    r = api.put("posts/99999", {"title": "x", "body": "y", "userId": 1})
    assert r.status_code == 404


# --- Known defects -----------------------------------------------------------
# These assert the behaviour a well-behaved REST API should have. They are
# marked xfail(strict=True): they are expected to fail today, and if the API is
# ever fixed they will XPASS, which strict mode reports as a failure so the
# defect list gets updated. See "Defects found" in README.md.


@pytest.mark.negative
@pytest.mark.xfail(strict=True, reason="DEF-01: PATCH on a missing post returns 200, PUT returns 404")
def test_patch_missing_post_returns_404(api):
    assert api.patch("posts/99999", {"title": "x"}).status_code == 404


@pytest.mark.negative
@pytest.mark.xfail(strict=True, reason="DEF-02: DELETE on a missing post returns 200")
def test_delete_missing_post_returns_404(api):
    assert api.delete("posts/99999").status_code == 404


@pytest.mark.negative
@pytest.mark.xfail(strict=True, reason="DEF-03: malformed JSON returns 500, not 400")
def test_malformed_json_returns_400(api):
    assert api.post_raw("posts", "{bad").status_code == 400


@pytest.mark.negative
@pytest.mark.xfail(strict=True, reason="DEF-04: 500 error body leaks a server stack trace")
def test_error_response_does_not_leak_stack_trace(api):
    body = api.post_raw("posts", "{bad").text
    for marker in ("at ", "node:internal", "SyntaxError", ".js:"):
        assert marker not in body, f"error body contains {marker!r}"
