"""Six API checks that go beyond 'status code is 200'."""
import time
import uuid

import requests

USER = {"name": "Ravi", "email": "ravi@example.test"}


def test_1_response_schema(base_url):
    body = requests.get(f"{base_url}/users/1", timeout=5).json()
    assert set(body) == {"id", "name", "email"}
    assert isinstance(body["id"], int) and isinstance(body["name"], str)


def test_2_headers_and_content_type(base_url):
    r = requests.get(f"{base_url}/users/1", timeout=5)
    assert r.headers["Content-Type"].startswith("application/json")


def test_3_latency_budget(base_url):
    start = time.perf_counter()
    requests.get(f"{base_url}/users/1", timeout=5)
    assert time.perf_counter() - start < 0.5  # generous budget for a local mock


def test_4_auth_required(base_url, auth):
    assert requests.post(f"{base_url}/users", json=USER, timeout=5).status_code == 401
    r = requests.post(f"{base_url}/users", json=USER, headers=auth, timeout=5)
    assert r.status_code == 201
    assert r.headers["Location"] == f"/users/{r.json()['id']}"


def test_5_idempotency_key_prevents_duplicates(base_url, auth):
    headers = {**auth, "Idempotency-Key": str(uuid.uuid4())}
    first = requests.post(f"{base_url}/users", json=USER, headers=headers, timeout=5)
    second = requests.post(f"{base_url}/users", json=USER, headers=headers, timeout=5)
    assert first.status_code == 201 and second.status_code == 200
    assert first.json()["id"] == second.json()["id"]


def test_6_error_bodies_are_useful(base_url, auth):
    missing = requests.get(f"{base_url}/users/9999", timeout=5)
    assert missing.status_code == 404
    assert missing.json()["error"] == "not_found" and "9999" in missing.json()["message"]
    bad = requests.post(f"{base_url}/users", json={"name": ""}, headers=auth, timeout=5)
    assert bad.status_code == 422 and bad.json()["error"] == "validation"


# Extra edge cases: the mock already handles these, so they are real checks, not placeholders.
def test_extra_non_numeric_id_is_400_not_404(base_url):
    r = requests.get(f"{base_url}/users/abc", timeout=5)
    assert r.status_code == 400
    assert r.json()["error"] == "invalid_id"


def test_extra_malformed_json_is_400(base_url, auth):
    r = requests.post(
        f"{base_url}/users",
        data="{not json",
        headers={**auth, "Content-Type": "application/json"},
        timeout=5,
    )
    assert r.status_code == 400
    assert r.json()["error"] == "bad_json"
