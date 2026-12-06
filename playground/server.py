"""Local teaching service; durable SQLite idempotency, not distributed production."""
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial

class Orders:
    def __init__(self, database=None):
        self.temp = tempfile.TemporaryDirectory() if database is None else None
        self.database = str(Path(self.temp.name)/"orders.sqlite3" if self.temp else database)
        with closing(sqlite3.connect(self.database, timeout=10)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, key TEXT NOT NULL UNIQUE, item TEXT NOT NULL)")
    def close(self):
        if self.temp:
            self.temp.cleanup()
    def submit(self, key, item):
        if not isinstance(key, str) or not key.strip() or len(key)>128 or not isinstance(item,str) or not item.strip() or len(item)>200:
            return 400, {"error":"invalid input"}
        with closing(sqlite3.connect(self.database, timeout=10)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            old=db.execute("SELECT id,item FROM orders WHERE key=?", (key,)).fetchone()
            if old:
                if old[1]!=item:
                    return 409, {"error":"key conflict"}
                return 200, {"id":old[0],"item":old[1]}
            cursor=db.execute("INSERT INTO orders(key,item) VALUES(?,?)", (key,item))
            return 201, {"id":cursor.lastrowid,"item":item}

class Handler(SimpleHTTPRequestHandler):
    orders = None
    def do_POST(self):
        if self.path != "/api/orders":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length","0"))
            if not 0 < size <= 4096:
                raise ValueError()
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict):
                raise ValueError()
            status, result = self.orders.submit(data.get("key"),data.get("item"))
        except (ValueError, UnicodeError):
            status, result = 400, {"error":"invalid JSON"}
        body = json.dumps(result).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass  # Commit preceded response delivery; retry with the same key.

def serve(port=8765):
    directory = str(Path(__file__).resolve().parent)
    database = Path(os.environ.get("UX_ORDER_DB", str(Path.home()/".ux-engineering-playground"/"orders.sqlite3"))).resolve()
    if Path(directory) in database.parents:
        raise ValueError("order database must not be served as a static asset")
    database.parent.mkdir(parents=True,exist_ok=True)
    Handler.orders = Orders(database)
    ThreadingHTTPServer(("127.0.0.1",port),partial(Handler,directory=directory)).serve_forever()

if __name__ == "__main__":
    serve()
