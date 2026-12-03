import hmac
import json
import os
import re
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

MAX_BODY = 1024 * 1024


def token_valid(expected, received):
    return hmac.compare_digest(expected.encode(), received.encode())


def event_record(body):
    payload = json.loads(body)
    if not isinstance(payload, dict) or payload.get("version") != "2.0.0":
        raise ValueError("Expected a Hotmart v2 event")
    event_id, event_type = payload.get("id"), payload.get("event")
    if not isinstance(event_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", event_id):
        raise ValueError("Invalid event ID")
    if not isinstance(event_type, str) or not re.fullmatch(r"[A-Z0-9_]{1,100}", event_type):
        raise ValueError("Invalid event type")
    data = payload.get("data")
    if not isinstance(data, dict):
        raise ValueError("Invalid event data")
    purchase = data.get("purchase")
    transaction = purchase.get("transaction") if isinstance(purchase, dict) else None
    if not isinstance(transaction, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", transaction):
        transaction = None
    return event_id, event_type, transaction


def save_event(path, record):
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS events (
            event_key TEXT PRIMARY KEY, event_type TEXT NOT NULL,
            order_id TEXT, received_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        db.execute("INSERT INTO events (event_key,event_type,order_id) VALUES (?,?,?) ON CONFLICT(event_key) DO NOTHING", record)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Keep request details out of the pilot logs.
        return

    def reply(self, status):
        self.send_response(status)
        self.end_headers()

    def do_GET(self):
        self.reply(200 if urlsplit(self.path).path == "/health" else 404)

    def do_POST(self):
        url = urlsplit(self.path)
        if url.path != "/webhooks/hotmart":
            return self.reply(404)
        token = os.environ.get("HOTMART_HOTTOK")
        path = os.environ.get("HOTMART_DB_PATH")
        if not token or not path:
            return self.reply(503)
        tokens = self.headers.get_all("X-HOTMART-HOTTOK") or []
        if len(tokens) != 1 or not token_valid(token, tokens[0]):
            return self.reply(401)
        if self.headers.get_content_type() != "application/json":
            return self.reply(415)
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self.reply(400)
        if not 0 < size <= MAX_BODY:
            return self.reply(413 if size > MAX_BODY else 400)
        self.connection.settimeout(10)
        try:
            body = self.rfile.read(size)
        except TimeoutError:
            return self.reply(408)
        if len(body) != size:
            return self.reply(400)
        try:
            record = event_record(body)
        except (ValueError, UnicodeError):
            return self.reply(400)
        try:
            save_event(path, record)
        except sqlite3.Error:
            return self.reply(503)
        self.reply(204)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
