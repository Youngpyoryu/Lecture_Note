import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from products_api import make_server, BASE


class CrudTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}{BASE}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, method, path="", data=None):
        body = json.dumps(data).encode() if data is not None else None
        req = Request(self.url + path, data=body, method=method,
                      headers={"Content-Type": "application/json"} if body else {})
        try:
            response = urlopen(req, timeout=3)
        except HTTPError as error:
            response = error
        with response:
            raw = response.read()
            return response.status, json.loads(raw) if raw else None

    def test_crud_and_validation(self):
        status, items = self.request("GET")
        self.assertEqual(status, 200)
        self.assertTrue(any(p["id"] == 101 for p in items))
        self.assertEqual(self.request("GET", "/101")[1]["name"], "Keyboard")
        status, items = self.request("GET", "?min_price=30000")
        self.assertEqual(status, 200)
        self.assertTrue(all(p["price"] >= 30000 for p in items))
        self.assertEqual(self.request("GET", "/999")[0], 404)
        self.assertEqual(self.request("GET", "?min_price=-1")[0], 400)
        self.assertEqual(self.request("POST", data={"name": "Bad", "price": -1})[0], 400)
        status, item = self.request("POST", data={"name": "Mouse", "price": 25000, "stock": 10})
        self.assertEqual(status, 201)
        path = "/" + str(item["id"])
        self.assertEqual(self.request("GET", path)[1]["price"], 25000)
        status, item = self.request("PATCH", path, {"price": 30000})
        self.assertEqual((status, item["price"]), (200, 30000))
        self.assertEqual(self.request("DELETE", path), (204, None))
        self.assertEqual(self.request("GET", path)[0], 404)


if __name__ == "__main__":
    unittest.main()
