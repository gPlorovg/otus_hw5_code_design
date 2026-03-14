from typing import Dict, List, Optional

import pytest

from domain.exceptions import (
    InsufficientStockError,
    OrderNotFoundError,
    ProductNotFoundError,
)
from domain.models import Order, Product
from domain.repositories import OrderRepository, ProductRepository
from domain.services import WarehouseService


class FakeProductRepository(ProductRepository):
    def __init__(self):
        self._store: Dict[int, Product] = {}
        self._next_id = 1

    def add(self, product: Product):
        product.id = self._next_id
        self._store[self._next_id] = product
        self._next_id += 1

    def get(self, product_id: int) -> Optional[Product]:
        return self._store.get(product_id)

    def list(self) -> List[Product]:
        return list(self._store.values())


class FakeOrderRepository(OrderRepository):
    def __init__(self):
        self._store: Dict[int, Order] = {}
        self._next_id = 1

    def add(self, order: Order):
        order.id = self._next_id
        self._store[self._next_id] = order
        self._next_id += 1

    def get(self, order_id: int) -> Optional[Order]:
        return self._store.get(order_id)

    def list(self) -> List[Order]:
        return list(self._store.values())


@pytest.fixture
def service():
    return WarehouseService(FakeProductRepository(), FakeOrderRepository())


def test_create_product_returns_product_with_id(service):
    product = service.create_product(name="Widget", quantity=5, price=10.0)
    assert product.id is not None
    assert product.name == "Widget"
    assert product.quantity == 5
    assert product.price == 10.0


def test_list_products_after_creation(service):
    service.create_product("A", 1, 1.0)
    service.create_product("B", 2, 2.0)
    assert len(service.list_products()) == 2


def test_get_product_returns_correct_product(service):
    product = service.create_product("Widget", 3, 5.0)
    fetched = service.get_product(product.id)
    assert fetched.id == product.id
    assert fetched.name == "Widget"


def test_get_product_raises_if_not_found(service):
    with pytest.raises(ProductNotFoundError):
        service.get_product(999)


def test_create_order_returns_order_with_id(service):
    product = service.create_product("Widget", 3, 5.0)
    order = service.create_order([product.id])
    assert order.id is not None
    assert len(order.products) == 1


def test_create_order_with_multiple_products(service):
    p1 = service.create_product("A", 1, 1.0)
    p2 = service.create_product("B", 2, 2.0)
    order = service.create_order([p1.id, p2.id])
    assert len(order.products) == 2


def test_create_order_raises_if_product_not_found(service):
    with pytest.raises(ProductNotFoundError):
        service.create_order([999])


def test_create_order_raises_if_product_out_of_stock(service):
    product = service.create_product("Widget", 0, 5.0)
    with pytest.raises(InsufficientStockError):
        service.create_order([product.id])


def test_get_order_raises_if_not_found(service):
    with pytest.raises(OrderNotFoundError):
        service.get_order(999)


def test_list_orders_after_creation(service):
    product = service.create_product("Widget", 5, 10.0)
    service.create_order([product.id])
    service.create_order([product.id])
    assert len(service.list_orders()) == 2


def test_add_product_to_order(service):
    p1 = service.create_product("A", 3, 1.0)
    p2 = service.create_product("B", 3, 2.0)
    order = service.create_order([p1.id])
    updated = service.add_product_to_order(order.id, p2.id)
    assert len(updated.products) == 2


def test_add_product_to_order_raises_if_order_not_found(service):
    product = service.create_product("Widget", 5, 10.0)
    with pytest.raises(OrderNotFoundError):
        service.add_product_to_order(999, product.id)


def test_add_product_to_order_raises_if_product_not_found(service):
    product = service.create_product("Widget", 5, 10.0)
    order = service.create_order([product.id])
    with pytest.raises(ProductNotFoundError):
        service.add_product_to_order(order.id, 999)


def test_add_product_to_order_raises_if_out_of_stock(service):
    p_ok = service.create_product("Available", 5, 1.0)
    p_empty = service.create_product("OutOfStock", 0, 1.0)
    order = service.create_order([p_ok.id])
    with pytest.raises(InsufficientStockError):
        service.add_product_to_order(order.id, p_empty.id)


def test_order_add_product():
    product = Product(id=1, name="X", quantity=1, price=1.0)
    order = Order(id=1)
    order.add_product(product)
    assert len(order.products) == 1
    assert order.products[0] is product
