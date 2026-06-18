from fastapi import FastAPI, HTTPException, Depends, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from config.db import Base, db_session, pyengine
from middleware.verify_token import get_current_user
from models.todo_model import Todo
from schema.todo_schema import TodoCreate, TodoUpdate, Todo as TodoSchema
from models.user_model import User as UserModel
from schema.user_schema import UserCreate, UserLogin, UserResponse
import bcrypt
import jwt
from config.dependency import get_db

Base.metadata.create_all(bind=pyengine)
app = FastAPI()


@app.post("/todos/create-todo", response_model=TodoSchema)
def create_todo(todo: TodoCreate, db: Session = Depends(get_db)):
    print(todo)
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo


@app.get("/todos/get-todo/{todo_id}", response_model=TodoSchema)
def get_todo(todo_id: int, db: Session = Depends(get_db)):
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()

    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")

    return db_todo


# user routes
@app.post("/users/create-user", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    hashed_password = bcrypt.hashpw(
        user.password.encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")
    db_user = UserModel(
        username=user.username, email=user.email, password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.post("/users/login")
def login_user(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(UserModel).filter(UserModel.email == user.email).first()

    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")

    if not bcrypt.checkpw(
        user.password.encode("utf-8"), db_user.password.encode("utf-8")
    ):
        raise HTTPException(status_code=401, detail="Incorrect password")

    payload = {
        "user_id": db_user.id,
        "username": db_user.username,
        "email": db_user.email,
    }

    jwt_token = jwt.encode(payload, "secret", algorithm="HS256")

    response = JSONResponse(content={"message": "Login successful"}, status_code=200)

    response.set_cookie(
        key="access_token",
        value=jwt_token,
        max_age=3600,
        httponly=True,
        secure=False,  # True in production HTTPS
        samesite="lax",
    )

    return response


@app.get("/users/me", response_model=UserResponse)
def read_users_me(current_user: UserModel = Depends(get_current_user)):
    return current_user


@app.post("/users/logout")
def logout_user(response: Response):
    response.delete_cookie(key="access_token")
    return {"message": "Logout successful"}
