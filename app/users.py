from fastapi import HTTPException, APIRouter, Depends
from .schemas import (
    ExistingUser,
    NewUser,
    UserResponse,
    ErrorResponse,
    UserLogin,
)
from . import user_service
from .database import get_connection
import psycopg

router =  APIRouter(prefix="/users")

@router.get("/message")
def get_message(value: str = Depends(user_service.get_message)):
    return value

@router.get("/{id}", response_model=UserResponse, responses={404: {"model": ErrorResponse}})
def get_user(id: int, connection: psycopg.Connection = Depends(get_connection)):
    return user_service.get_user(id, connection)

    
@router.get("/", response_model=list[UserResponse])
def get_users(connection: psycopg.Connection = Depends(get_connection)):
    return user_service.get_users(connection)

@router.post("/", response_model=UserResponse, responses={409: {"model": ErrorResponse}})
def post_user(user: NewUser, connection: psycopg.Connection = Depends(get_connection)):
    row = user_service.post_user(user, connection)
    return row

@router.post("/auth/login", response_model=UserResponse, responses={401: {"model": ErrorResponse}})
def authenticate_user_login(user: UserLogin, connection: psycopg.Connection = Depends(get_connection)):
    return user_service.authenticate_user_login(user, connection)

@router.put("/{id}", response_model=UserResponse, responses={404: {"model": ErrorResponse}})
def update_user(user: ExistingUser, id: int, connection: psycopg.Connection = Depends(get_connection)):
    return user_service.update_user(user, id, connection)

@router.delete("/{id}", responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}})
def delete_user(id: int, connection: psycopg.Connection = Depends(get_connection)):
    row = user_service.delete_user(id, connection)
    return row




    
