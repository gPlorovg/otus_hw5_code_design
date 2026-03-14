from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from domain.services import WarehouseService
from infrastructure.database import DATABASE_URL
from infrastructure.orm import Base
from infrastructure.unit_of_work import SqlAlchemyUnitOfWork

engine = create_engine(DATABASE_URL)
SessionFactory = sessionmaker(bind=engine)
Base.metadata.create_all(engine)


def main():
    with SqlAlchemyUnitOfWork(SessionFactory()) as uow:
        service = WarehouseService(uow.products, uow.orders)

        product = service.create_product(name="Widget", quantity=10, price=9.99)
        uow.commit()
        print(f"Created product: {product}")

        order = service.create_order(product_ids=[product.id])
        uow.commit()
        print(f"Created order: {order}")

        order = service.add_product_to_order(order.id, product.id)
        uow.commit()
        print(f"Updated order: {order}")

        print(f"All products: {service.list_products()}")
        print(f"All orders: {service.list_orders()}")


if __name__ == "__main__":
    main()
