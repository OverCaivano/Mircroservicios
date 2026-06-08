from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from database import Base, engine, SessionLocal
from models import User

Base.metadata.create_all(bind=engine)

app = FastAPI(title="User Service")

class UserCreate(BaseModel):
    name: str
    email: str
    password: str

@app.get("/")
def home():
    return {"message": "User Service Running"}

@app.post("/users")
def create_user(user: UserCreate):

    db = SessionLocal()

    new_user = User(
        name=user.name,
        email=user.email,
        password=user.password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.get("/users")
def get_users():

    db = SessionLocal()

    return db.query(User).all()

@app.get("/users/{user_id}")
def get_user(user_id: int):

    db = SessionLocal()

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )

    return user

@app.put("/users/{user_id}")
def update_user(user_id: int, updated_user: UserCreate):

    db = SessionLocal()

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )

    user.name = updated_user.name
    user.email = updated_user.email
    user.password = updated_user.password

    db.commit()
    db.refresh(user)

    return user

@app.delete("/users/{user_id}")
def delete_user(user_id: int):

    db = SessionLocal()

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )

    db.delete(user)
    db.commit()

    return {
        "message": "Usuario eliminado correctamente"
    }