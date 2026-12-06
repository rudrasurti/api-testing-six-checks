"""Tiny local mock API (standard library only) used by the tests.

Endpoints
  GET  /users/<id>   200 JSON user, 404 JSON error body
  POST /users        201 JSON user + Location header; needs Bearer token, else 401
                     Idempotency-Key header: same key returns the same user (200), not a new one
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = "test-token"


class State:
    def __init__(self):
        self.users = {1: {"id": 1, "name": "Asha", "email": "asha@example.test"}}
        self.next_id = 2
        self.idem = {}


def make_handler(state):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, headers=None):
            data = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path.startswith("/users/"):
                try:
                    uid = int(self.path.rsplit("/", 1)[1])
                except ValueError:
                    return self._send(400, {"error": "invalid_id", "message": "id must be an integer"})
                user = state.users.get(uid)
                if user:
                    return self._send(200, user)
                return self._send(404, {"error": "not_found", "message": f"user {uid} does not exist"})
            self._send(404, {"error": "not_found", "message": "no such route"})

        def do_POST(self):
            if self.path != "/users":
                return self._send(404, {"error": "not_found", "message": "no such route"})
            if self.headers.get("Authorization") != f"Bearer {TOKEN}":
                return self._send(401, {"error": "unauthorized", "message": "missing or bad token"})
            length = int(self.headers.get("Content-Length", 0))
            try:
                payload = json.loads(self.rfile.read(length) or b"{}")
            except json.JSONDecodeError:
                return self._send(400, {"error": "bad_json", "message": "body is not valid JSON"})
            if not payload.get("name") or "@" not in payload.get("email", ""):
                return self._send(422, {"error": "validation", "message": "name and a valid email are required"})
            key = self.headers.get("Idempotency-Key")
            if key and key in state.idem:
                return self._send(200, state.users[state.idem[key]])
            uid = state.next_id
            state.next_id += 1
            state.users[uid] = {"id": uid, "name": payload["name"], "email": payload["email"]}
            if key:
                state.idem[key] = uid
            self._send(201, state.users[uid], {"Location": f"/users/{uid}"})

    return Handler


def start(port=0):
    state = State()
    server = HTTPServer(("127.0.0.1", port), make_handler(state))
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, state
