from fastapi import HTTPException, APIRouter
from .schemas import (
    ExistingUser,
    NewUser,
    UserResponse,
    ErrorResponse
)
from . import user_service
from .exceptions import UserActiveError, UserNotFoundError

router =  APIRouter(prefix="/users")

@router.get("/{id}", response_model=UserResponse, responses={404: {"model": ErrorResponse}})
def get_user(id: int):
    return user_service.get_user(id)

    
@router.get("/", response_model=list[UserResponse])
def get_users():
    return user_service.get_users()

@router.post("/", response_model=UserResponse)
def post_user(user: NewUser):
    row = user_service.post_user(user)
    return row

@router.put("/{id}", response_model=UserResponse, responses={404: {"model": ErrorResponse}})
def update_user(user: ExistingUser, id: int):
    return user_service.update_user(user, id)

@router.delete("/{id}", responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}})
def delete_user(id: int):
    row = user_service.delete_user(id)
    return row
    
