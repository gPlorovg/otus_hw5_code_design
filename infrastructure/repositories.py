from typing import List, Optional

from sqlalchemy.orm import Session

from domain.models import Order, Product
from domain.repositories import OrderRepository, ProductRepository

from .orm import OrderORM, ProductORM


class SqlAlchemyProductRepository(ProductRepository):
    def __init__(self, session: Session):
        self.session = session

    def add(self, product: Product):
        product_orm = ProductORM(
            name=product.name,
            quantity=product.quantity,
            price=product.price,
        )
        self.session.add(product_orm)
        self.session.flush()
        product.id = product_orm.id

    def get(self, product_id: int) -> Optional[Product]:
        product_orm = self.session.query(ProductORM).filter_by(id=product_id).first()
        if product_orm is None:
            return None
        return Product(
            id=product_orm.id,
            name=product_orm.name,
            quantity=product_orm.quantity,
            price=product_orm.price,
        )

    def list(self) -> List[Product]:
        return [
            Product(id=p.id, name=p.name, quantity=p.quantity, price=p.price)
            for p in self.session.query(ProductORM).all()
        ]


class SqlAlchemyOrderRepository(OrderRepository):
    def __init__(self, session: Session):
        self.session = session

    def add(self, order: Order):
        order_orm = OrderORM()
        order_orm.products = [
            self.session.query(ProductORM).filter_by(id=p.id).one()
            for p in order.products
        ]
        self.session.add(order_orm)
        self.session.flush()
        order.id = order_orm.id

    def get(self, order_id: int) -> Optional[Order]:
        order_orm = self.session.query(OrderORM).filter_by(id=order_id).first()
        if order_orm is None:
            return None
        products = [
            Product(id=p.id, name=p.name, quantity=p.quantity, price=p.price)
            for p in order_orm.products
        ]
        return Order(id=order_orm.id, products=products)

    def list(self) -> List[Order]:
        orders = []
        for order_orm in self.session.query(OrderORM).all():
            products = [
                Product(id=p.id, name=p.name, quantity=p.quantity, price=p.price)
                for p in order_orm.products
            ]
            orders.append(Order(id=order_orm.id, products=products))
        return orders
