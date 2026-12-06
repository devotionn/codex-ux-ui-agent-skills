"""Local demonstration only; no real orders or external services."""
import json
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial

class Orders:
    def __init__(self):
        self.lock = threading.Lock()
        self.by_key = {}
    def submit(self, key, item):
        if not isinstance(key, str) or not key.strip() or len(key)>128 or not isinstance(item,str) or not item.strip() or len(item)>200:
            return 400, {"error":"invalid input"}
        with self.lock:
            if key in self.by_key:
                old = self.by_key[key]
                if old["item"] != item:
                    return 409, {"error":"key conflict"}
                return 200, old.copy()
            result = {"id":len(self.by_key)+1,"item":item}
            self.by_key[key] = result
            return 201, result.copy()

class Handler(SimpleHTTPRequestHandler):
    orders = Orders()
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
        self.wfile.write(body)

def serve(port=8765):
    directory = str(Path(__file__).resolve().parent)
    ThreadingHTTPServer(("127.0.0.1",port),partial(Handler,directory=directory)).serve_forever()

if __name__ == "__main__":
    serve()
