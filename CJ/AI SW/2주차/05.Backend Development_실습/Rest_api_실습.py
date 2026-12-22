from fastapi import FastAPI, HTTPException, Query, Response
from pydantic import BaseModel, Field

app = FastAPI(title="Shop API Practice")

class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    category: str = Field(min_length=1)
    price: int = Field(ge=0)
    stock: int = Field(ge=0)


class ProductPatch(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    category: str | None = Field(default=None, min_length=1)
    price: int | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)


class UserCreate(BaseModel):
    name: str = Field(min_length=1)
    email: str = Field(min_length=3)


class UserPatch(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    email: str | None = Field(default=None, min_length=3)


class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    user_id: int


class OrderStatusPatch(BaseModel):
    status: str = Field(min_length=1)  # 예: paid, shipped, delivered


class DeliveryStatusUpdate(BaseModel):
    status: str = Field(min_length=1)  # 예: in_transit, delivered

products: dict[int, dict] = {
    101: {
        "id": 101,
        "name": "Keyboard",
        "category": "전자기기",
        "price": 45000,
        "stock": 100,
    },
    102: {
        "id": 102,
        "name": "Mouse",
        "category": "전자기기",
        "price": 25000,
        "stock": 50,
    },
}
users: dict[int, dict] = {
    1: {"id": 1, "name": "홍길동", "email": "hong@example.com"}
}
carts: dict[int, list[dict]] = {1: []}
orders: dict[int, dict] = {}
deliveries: dict[int, dict] = {}

next_product_id = 103
next_user_id = 2
next_cart_item_id = 1
next_order_id = 1
next_delivery_id = 1


def get_product_or_404(product_id: int) -> dict:
    if product_id not in products:
        raise HTTPException(404, "Product not found")
    return products[product_id]


def get_user_or_404(user_id: int) -> dict:
    if user_id not in users:
        raise HTTPException(404, "User not found")
    return users[user_id]


def get_order_or_404(order_id: int) -> dict:
    if order_id not in orders:
        raise HTTPException(404, "Order not found")
    return orders[order_id]


def validate_no_null(changes: dict) -> None:
    if any(v is None for v in changes.values()):
        raise HTTPException(422, "Null is not allowed")

@app.get("/products")
def list_products(
    category: str | None = Query(default=None, description="카테고리 필터"),
    page: int = Query(default=1, ge=1, description="페이지 번호"),
    size: int = Query(default=10, ge=1, le=100, description="페이지 크기"),
):
    items = list(products.values())
    if category is not None:
        items = [p for p in items if p["category"] == category]
    start = (page - 1) * size
    end = start + size
    return {"page": page, "size": size, "total": len(items), "items": items[start:end]}


@app.get("/products/{product_id}")
def get_product(product_id: int):
    return get_product_or_404(product_id)


@app.post("/products", status_code=201)
def create_product(product: ProductCreate, response: Response):
    global next_product_id
    new_id = next_product_id
    next_product_id += 1
    products[new_id] = {"id": new_id, **product.model_dump()}
    response.headers["Location"] = f"/products/{new_id}"
    return products[new_id]


@app.put("/products/{product_id}")
def replace_product(product_id: int, product: ProductCreate):
    get_product_or_404(product_id)
    products[product_id] = {"id": product_id, **product.model_dump()}
    return products[product_id]


@app.patch("/products/{product_id}")
def update_product(product_id: int, patch: ProductPatch):
    product = get_product_or_404(product_id)
    changes = patch.model_dump(exclude_unset=True)
    validate_no_null(changes)
    product.update(changes)
    return product


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):
    get_product_or_404(product_id)
    del products[product_id]
    return Response(status_code=204)

@app.post("/users", status_code=201)
def create_user(user: UserCreate, response: Response):
    global next_user_id
    new_id = next_user_id
    next_user_id += 1
    users[new_id] = {"id": new_id, **user.model_dump()}
    carts[new_id] = []
    response.headers["Location"] = f"/users/{new_id}"
    return users[new_id]


@app.get("/users/{user_id}")
def get_user(user_id: int):
    return get_user_or_404(user_id)


@app.patch("/users/{user_id}")
def update_user(user_id: int, patch: UserPatch):
    user = get_user_or_404(user_id)
    changes = patch.model_dump(exclude_unset=True)
    validate_no_null(changes)
    user.update(changes)
    return user

@app.get("/users/{user_id}/cart")
def get_cart(user_id: int):
    get_user_or_404(user_id)
    return {"user_id": user_id, "items": carts.get(user_id, [])}


@app.post("/users/{user_id}/cart/items", status_code=201)
def add_cart_item(user_id: int, payload: CartItemCreate):
    global next_cart_item_id
    get_user_or_404(user_id)
    product = get_product_or_404(payload.product_id)

    item = {
        "item_id": next_cart_item_id,
        "product_id": product["id"],
        "name": product["name"],
        "price": product["price"],
        "quantity": payload.quantity,
    }
    next_cart_item_id += 1
    carts.setdefault(user_id, []).append(item)
    return item


@app.delete("/users/{user_id}/cart/items/{item_id}", status_code=204)
def delete_cart_item(user_id: int, item_id: int):
    get_user_or_404(user_id)
    items = carts.get(user_id, [])
    for idx, item in enumerate(items):
        if item["item_id"] == item_id:
            del items[idx]
            return Response(status_code=204)
    raise HTTPException(404, "Cart item not found")

@app.post("/orders", status_code=201)
def create_order(payload: OrderCreate, response: Response):
    global next_order_id, next_delivery_id
    get_user_or_404(payload.user_id)
    cart_items = carts.get(payload.user_id, [])
    if not cart_items:
        raise HTTPException(400, "Cart is empty")

    order_id = next_order_id
    next_order_id += 1
    total_price = sum(item["price"] * item["quantity"] for item in cart_items)

    orders[order_id] = {
        "id": order_id,
        "user_id": payload.user_id,
        "items": list(cart_items),
        "total_price": total_price,
        "status": "pending",
    }

    delivery_id = next_delivery_id
    next_delivery_id += 1
    deliveries[delivery_id] = {
        "id": delivery_id,
        "order_id": order_id,
        "status": "ready",
    }

    carts[payload.user_id] = []
    response.headers["Location"] = f"/orders/{order_id}"
    return orders[order_id]


@app.get("/users/{user_id}/orders")
def list_user_orders(user_id: int):
    get_user_or_404(user_id)
    return [o for o in orders.values() if o["user_id"] == user_id]


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    return get_order_or_404(order_id)


@app.patch("/orders/{order_id}/status")
def update_order_status(order_id: int, payload: OrderStatusPatch):
    order = get_order_or_404(order_id)
    order["status"] = payload.status
    return order

@app.get("/orders/{order_id}/delivery")
def get_order_delivery(order_id: int):
    get_order_or_404(order_id)
    for delivery in deliveries.values():
        if delivery["order_id"] == order_id:
            return delivery
    raise HTTPException(404, "Delivery not found")


@app.post("/deliveries/{delivery_id}")
def update_delivery_status(delivery_id: int, payload: DeliveryStatusUpdate):
    if delivery_id not in deliveries:
        raise HTTPException(404, "Delivery not found")
    deliveries[delivery_id]["status"] = payload.status
    return deliveries[delivery_id]