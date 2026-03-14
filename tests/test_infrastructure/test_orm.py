import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from domain.models import Order, Product
from infrastructure.orm import Base
from infrastructure.repositories import (
    SqlAlchemyOrderRepository,
    SqlAlchemyProductRepository,
)


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    s = Session()
    yield s
    s.close()


def test_add_and_get_product(session):
    repo = SqlAlchemyProductRepository(session)
    product = Product(id=None, name="Widget", quantity=5, price=9.99)
    repo.add(product)
    session.commit()
    fetched = repo.get(product.id)
    assert fetched is not None
    assert fetched.name == "Widget"
    assert fetched.quantity == 5
    assert fetched.price == 9.99


def test_get_product_returns_none_if_missing(session):
    repo = SqlAlchemyProductRepository(session)
    assert repo.get(999) is None


def test_list_products(session):
    repo = SqlAlchemyProductRepository(session)
    repo.add(Product(id=None, name="A", quantity=1, price=1.0))
    repo.add(Product(id=None, name="B", quantity=2, price=2.0))
    session.commit()
    assert len(repo.list()) == 2


def test_add_and_get_order(session):
    product_repo = SqlAlchemyProductRepository(session)
    order_repo = SqlAlchemyOrderRepository(session)
    product = Product(id=None, name="Widget", quantity=5, price=9.99)
    product_repo.add(product)
    session.commit()
    order = Order(id=None, products=[product])
    order_repo.add(order)
    session.commit()
    fetched = order_repo.get(order.id)
    assert fetched is not None
    assert len(fetched.products) == 1
    assert fetched.products[0].name == "Widget"


def test_get_order_returns_none_if_missing(session):
    repo = SqlAlchemyOrderRepository(session)
    assert repo.get(999) is None
