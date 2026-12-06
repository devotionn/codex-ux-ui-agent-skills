import unittest
from concurrent.futures import ThreadPoolExecutor
from playground.server import Orders

class OrderTests(unittest.TestCase):
    def test_replay_and_conflict(self):
        orders=Orders()
        self.assertEqual(orders.submit("key","item"),(201,{"id":1,"item":"item"}))
        self.assertEqual(orders.submit("key","item"),(200,{"id":1,"item":"item"}))
        self.assertEqual(orders.submit("key","other")[0],409)
        self.assertEqual(orders.submit("new","item")[1]["id"],2)
    def test_concurrent(self):
        orders=Orders()
        with ThreadPoolExecutor(max_workers=8) as pool:
            results=list(pool.map(lambda _:orders.submit("same","item"),range(32)))
        self.assertEqual(sum(status==201 for status,_ in results),1)
        self.assertEqual({obj["id"] for _,obj in results},{1})
    def test_invalid(self):
        for key,item in [("", "x"), (None,"x"),("a",""),("a",{})]:
            self.assertEqual(Orders().submit(key,item)[0],400)
