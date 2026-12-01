"""Thin wrapper around the JSONPlaceholder REST API.

Keeping HTTP details here means the tests read as behaviour ("get a post",
"create a post") instead of URL building, and the base URL can be swapped
with the API_BASE_URL environment variable.
"""
import os

import requests

DEFAULT_BASE_URL = "https://jsonplaceholder.typicode.com"
DEFAULT_TIMEOUT = 10  # seconds


class ApiClient:
    def __init__(self, base_url=None, timeout=DEFAULT_TIMEOUT):
        self.base_url = (base_url or os.getenv("API_BASE_URL", DEFAULT_BASE_URL)).rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def _url(self, path):
        return f"{self.base_url}/{path.lstrip('/')}"

    def get(self, path, **params):
        return self.session.get(self._url(path), params=params or None, timeout=self.timeout)

    def post(self, path, body):
        return self.session.post(self._url(path), json=body, timeout=self.timeout)

    def post_raw(self, path, data, content_type="application/json"):
        """POST an exact string, e.g. deliberately malformed JSON."""
        return self.session.post(self._url(path), data=data,
                                 headers={"Content-Type": content_type}, timeout=self.timeout)

    def put(self, path, body):
        return self.session.put(self._url(path), json=body, timeout=self.timeout)

    def patch(self, path, body):
        return self.session.patch(self._url(path), json=body, timeout=self.timeout)

    def delete(self, path):
        return self.session.delete(self._url(path), timeout=self.timeout)

    def close(self):
        self.session.close()
