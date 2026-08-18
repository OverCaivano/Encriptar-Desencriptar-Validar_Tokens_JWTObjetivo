from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import Order
from repositories.order_repository import OrderRepository
from schemas.order import OrderCreate


class OrderService:
    """Business rules for the Order Service."""

    def __init__(self, repository: OrderRepository):
        self.repository = repository

    def create(self, db: Session, data: OrderCreate) -> Order:
        return self.repository.create(
            db,
            Order(
                user_id=data.user_id,
                product=data.product,
                quantity=data.quantity,
                status="Pendiente",
            ),
        )

    def get_all(self, db: Session) -> list[Order]:
        return self.repository.get_all(db)

    def get_by_id(self, db: Session, order_id: int) -> Order:
        order = self.repository.get_by_id(db, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Pedido no encontrado")
        return order

    def update(self, db: Session, order_id: int, data: OrderCreate) -> Order:
        order = self.get_by_id(db, order_id)
        order.user_id = data.user_id
        order.product = data.product
        order.quantity = data.quantity
        return self.repository.update(db, order)

    def delete(self, db: Session, order_id: int) -> None:
        order = self.get_by_id(db, order_id)
        self.repository.delete(db, order)
