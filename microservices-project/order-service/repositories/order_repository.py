from sqlalchemy.orm import Session

from models import Order


class OrderRepository:
    """Persistence operations for orders."""

    def create(self, db: Session, order: Order) -> Order:
        db.add(order)
        db.commit()
        db.refresh(order)
        return order

    def get_all(self, db: Session) -> list[Order]:
        return db.query(Order).all()

    def get_by_id(self, db: Session, order_id: int) -> Order | None:
        return db.query(Order).filter(Order.id == order_id).first()

    def update(self, db: Session, order: Order) -> Order:
        db.commit()
        db.refresh(order)
        return order

    def delete(self, db: Session, order: Order) -> None:
        db.delete(order)
        db.commit()
