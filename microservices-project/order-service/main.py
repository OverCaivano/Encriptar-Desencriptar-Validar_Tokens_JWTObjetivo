from fastapi import Depends, FastAPI, Header, HTTPException
import requests
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from repositories.order_repository import OrderRepository
from schemas.order import OrderCreate, OrderResponse
from security import get_current_user
from services.order_service import OrderService

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Order Service", version="2.0.0")

order_service = OrderService(OrderRepository())


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "Order Service Running"}


@app.post("/orders", response_model=OrderResponse)
def create_order(
    order: OrderCreate,
    authorization: str | None = Header(default=None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderResponse:
    try:
        response = requests.get(
            f"http://user-service:8000/users/{order.user_id}",
            headers={"Authorization": authorization},
            timeout=5,
        )
    except requests.exceptions.RequestException as exc:
        raise HTTPException(
            status_code=503,
            detail="No se pudo conectar con User Service",
        ) from exc

    if response.status_code == 401:
        raise HTTPException(status_code=401, detail="Token rechazado por User Service")
    if response.status_code != 200:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    return order_service.create(db, order)


@app.get("/orders", response_model=list[OrderResponse])
def get_orders(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> list[OrderResponse]:
    return order_service.get_all(db)


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> OrderResponse:
    return order_service.get_by_id(db, order_id)


@app.put("/orders/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> OrderResponse:
    return order_service.update(db, order_id, order_data)


@app.delete("/orders/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> dict[str, str]:
    order_service.delete(db, order_id)
    return {"message": "Pedido eliminado correctamente"}
