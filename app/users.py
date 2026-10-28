from fastapi import HTTPException, APIRouter
from .schemas import (
    User,
    UserResponse,
)
from . import user_repository

router =  APIRouter(prefix="/users")

@router.get("/{id}", response_model=UserResponse)
def get_user(id: int):
    row = user_repository.get_user(id)
    if row:
        return row
    raise HTTPException(status_code=404, detail="Item not found!")

    
@router.get("/", response_model=list[UserResponse])
def get_users():
    return user_repository.get_users()

@router.post("/", response_model=UserResponse)
def post_user(user: User):
    row = user_repository.post_user(user)
    return row

@router.put("/{id}", response_model=UserResponse)
def update_user(user: User, id: int):
    row = user_repository.update_user(user, id)
    if row:
        return row
    raise HTTPException(status_code=404, detail="No user exist with that id")

@router.delete("/{id}")
def delete_user(id: int):
    row = user_repository.delete_user(id)
    if row:
        return row
    raise HTTPException(status_code=404, detail="Item not found!")
