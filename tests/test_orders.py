import sqlite3
import tempfile
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from playground.server import Orders

class OrderTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"orders.sqlite3"
        self.orders=Orders(self.path)

    def records(self):
        with sqlite3.connect(self.path) as db:
            return db.execute("SELECT id,key,item FROM orders ORDER BY id").fetchall()

    def test_replay_and_conflict(self):
        self.assertEqual(self.orders.submit("key","item"),(201,{"id":1,"item":"item"}))
        self.assertEqual(self.orders.submit("key","item"),(200,{"id":1,"item":"item"}))
        self.assertEqual(self.orders.submit("key","other")[0],409)
        self.assertEqual(self.orders.submit("new","other"),(201,{"id":2,"item":"other"}))
        self.assertEqual(self.records(),[(1,"key","item"),(2,"new","other")])

    def test_concurrent(self):
        other=Orders(self.path)
        with ThreadPoolExecutor(max_workers=8) as pool:
            results=list(pool.map(lambda i:(self.orders if i%2 else other).submit("same","item"),range(32)))
        self.assertEqual(sum(status==201 for status,_ in results),1)
        self.assertEqual({obj["id"] for _,obj in results},{1})
        self.assertEqual(self.records(),[(1,"same","item")])

    def test_response_loss_and_reopen(self):
        self.orders.submit("lost","payload") # Deliberately discard result at the caller, not real network injection.
        reopened=Orders(self.path)
        self.assertEqual(reopened.submit("lost","payload"),(200,{"id":1,"item":"payload"}))
        self.assertEqual(self.records(),[(1,"lost","payload")])

    def test_invalid(self):
        for key,item in [("", "x"), (None,"x"),("a",""),("a",{})]:
            self.assertEqual(self.orders.submit(key,item)[0],400)
        self.assertEqual(self.records(),[])
