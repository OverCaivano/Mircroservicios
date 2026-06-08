from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from database import Base, engine, SessionLocal
from models import Order

import requests

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Order Service")


class OrderCreate(BaseModel):
    user_id: int
    product: str
    quantity: int


@app.get("/")
def home():
    return {"message": "Order Service Running"}


@app.post("/orders")
def create_order(order: OrderCreate):

    try:
        response = requests.get(
            f"http://user-service:8000/users/{order.user_id}",
            timeout=5
        )
    except requests.exceptions.RequestException:
        raise HTTPException(
            status_code=500,
            detail="No se pudo conectar con User Service"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )

    db = SessionLocal()

    new_order = Order(
        user_id=order.user_id,
        product=order.product,
        quantity=order.quantity,
        status="Pendiente"
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return new_order


@app.get("/orders")
def get_orders():

    db = SessionLocal()

    return db.query(Order).all()


@app.get("/orders/{order_id}")
def get_order(order_id: int):

    db = SessionLocal()

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    return order

@app.put("/orders/{order_id}")
def update_order(order_id: int, order_data: OrderCreate):

    db = SessionLocal()

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    order.user_id = order_data.user_id
    order.product = order_data.product
    order.quantity = order_data.quantity

    db.commit()
    db.refresh(order)

    return order

@app.delete("/orders/{order_id}")
def delete_order(order_id: int):

    db = SessionLocal()

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    db.delete(order)
    db.commit()

    return {
        "message": "Pedido eliminado correctamente"
    }