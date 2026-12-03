import json
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from app import event_record, save_event, token_valid

assert token_valid("secret", "secret")
assert not token_valid("secret", "wrong")
envelope = {"id": "event-1", "event": "PURCHASE_APPROVED", "version": "2.0.0",
            "data": {"purchase": {"transaction": "HP123"}}}
record = event_record(json.dumps(envelope).encode())
assert record == ("event-1", "PURCHASE_APPROVED", "HP123")
cart = dict(envelope, id="event-2", event="PURCHASE_OUT_OF_SHOPPING_CART", data={})
assert event_record(json.dumps(cart).encode()) == ("event-2", "PURCHASE_OUT_OF_SHOPPING_CART", None)
try:
    event_record(b'{"id":"event-3","version":"1.0.0"}')
except ValueError:
    pass
else:
    raise AssertionError("Expected old payload to be rejected")
with TemporaryDirectory() as directory:
    path = Path(directory) / "events.sqlite"
    save_event(path, record)
    save_event(path, record)
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 1
