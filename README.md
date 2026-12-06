# api-testing-six-checks

Six API checks that go beyond "the status code is 200", written with pytest and requests against a tiny local mock API (standard library only, no external service needed).

| # | Check | What it proves |
|---|---|---|
| 1 | Response schema | Exact field set and types, not just "some JSON" |
| 2 | Headers | Content-Type is JSON |
| 3 | Latency budget | Response arrives inside a time budget |
| 4 | Auth required | 401 without a token; 201 with one and a correct Location header |
| 5 | Idempotency key | Repeating a POST with the same key does not create a duplicate |
| 6 | Useful error bodies | 404/422 return a machine-readable error code and a clear message |

## Run

```bash
pip install -r requirements.txt
pytest -q
```

Last run (Python 3.x, pytest 9.1, requests 2.34): `6 passed in 0.58s`.

## Notes

- The mock server in `mock_api.py` starts on a random free port for the test session.
- The latency budget (0.5 s) is generous because the target is local; set a budget that matches your real service.
- Why this exists: a status code alone can hide a wrong body, a missing auth check, or duplicate writes.

Author: Rudra Surti, Senior SDET. MIT License.
