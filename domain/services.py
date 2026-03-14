from typing import List

from .exceptions import InsufficientStockError, OrderNotFoundError, ProductNotFoundError
from .models import Order, Product
from .repositories import OrderRepository, ProductRepository


class WarehouseService:
    def __init__(self, product_repo: ProductRepository, order_repo: OrderRepository):
        self.product_repo = product_repo
        self.order_repo = order_repo

    def create_product(self, name: str, quantity: int, price: float) -> Product:
        product = Product(id=None, name=name, quantity=quantity, price=price)
        self.product_repo.add(product)
        return product

    def get_product(self, product_id: int) -> Product:
        product = self.product_repo.get(product_id)
        if product is None:
            raise ProductNotFoundError(f"Product with id={product_id} not found")
        return product

    def list_products(self) -> List[Product]:
        return self.product_repo.list()

    def create_order(self, product_ids: List[int]) -> Order:
        products = []
        for pid in product_ids:
            product = self.product_repo.get(pid)
            if product is None:
                raise ProductNotFoundError(f"Product with id={pid} not found")
            if product.quantity <= 0:
                raise InsufficientStockError(
                    f"Product '{product.name}' is out of stock"
                )
            products.append(product)
        order = Order(id=None, products=products)
        self.order_repo.add(order)
        return order

    def get_order(self, order_id: int) -> Order:
        order = self.order_repo.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order with id={order_id} not found")
        return order

    def list_orders(self) -> List[Order]:
        return self.order_repo.list()

    def add_product_to_order(self, order_id: int, product_id: int) -> Order:
        order = self.order_repo.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order with id={order_id} not found")
        product = self.product_repo.get(product_id)
        if product is None:
            raise ProductNotFoundError(f"Product with id={product_id} not found")
        if product.quantity <= 0:
            raise InsufficientStockError(f"Product '{product.name}' is out of stock")
        order.add_product(product)
        return order
