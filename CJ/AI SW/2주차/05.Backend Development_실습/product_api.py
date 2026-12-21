"""Local curl GET practice API. Run: python products_api.py"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

PRODUCTS = [
    {"id": 101, "name": "Keyboard", "price": 45000},
    {"id": 102, "name": "Mouse", "price": 25000},
    {"id": 103, "name": "Monitor", "price": 180000},
]


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        base = "/api/v1/products"
        if url.path == base:
            params = parse_qs(url.query, keep_blank_values=True)
            try:
                minimum = int(params.get("min_price", ["0"])[0])
                if minimum < 0:
                    raise ValueError
            except ValueError:
                self.send_json(400, {
                    "error": "min_price must be a non-negative integer"
                })
                return
            self.send_json(200, [p for p in PRODUCTS if p["price"] >= minimum])
        elif url.path.startswith(base + "/"):
            product_id = url.path[len(base) + 1:]
            product = next(
                (p for p in PRODUCTS if str(p["id"]) == product_id), None
            )
            self.send_json(200, product) if product else self.send_json(
                404, {"error": "Not Found"}
            )
        else:
            self.send_json(404, {"error": "Not Found"})


if __name__ == "__main__":
    print("Practice API: http://localhost:8000/api/v1/products", flush=True)
    try:
        HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")