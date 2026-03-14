from sqlalchemy.orm import Session

from domain.unit_of_work import UnitOfWork

from .repositories import SqlAlchemyOrderRepository, SqlAlchemyProductRepository


class SqlAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session: Session):
        self.session = session
        self.products: SqlAlchemyProductRepository = None
        self.orders: SqlAlchemyOrderRepository = None

    def __enter__(self):
        self.products = SqlAlchemyProductRepository(self.session)
        self.orders = SqlAlchemyOrderRepository(self.session)
        return self

    def __exit__(self, exception_type, exception_value, traceback):
        if exception_type:
            self.rollback()
        self.session.close()

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()
