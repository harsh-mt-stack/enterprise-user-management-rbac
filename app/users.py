from fastapi import HTTPException, APIRouter, Depends, Response, Cookie, status
from .schemas import (
    ExistingUser,
    NewUser,
    UserResponse,
    UserSessionResponse,
    ErrorResponse,
    UserLogin,
    UserLogout,
    UserRole,
    UserStatus,
    AuthUser,
    UserRoleInfo,
    ActiveUsersInfo
)
from . import user_service
from .database import get_connection, create_connection
from .user_authentication import validate_user_session, validate_user_permission
import psycopg

router =  APIRouter(prefix="/users")
'''
@router.get("/", response_model=list[UserResponse], responses = {401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}})
def get_users(
    current_user = Depends(validate_user_permission), 
    connection: psycopg.Connection = Depends(get_connection, scope="function")):
    
    return user_service.get_users(current_user, connection)
'''

@router.get("/", response_model=list[ActiveUsersInfo])
def get_users(active: bool|None = None, current_user=Depends(validate_user_permission), connection=Depends(get_connection, scope="function")):
    return user_service.get_users(current_user, connection, active)

@router.get("/auth/me", response_model=AuthUser, responses={401: {"model": ErrorResponse}})
def check_active_session(authenticated_user = Depends(validate_user_session), authorized_user = Depends(validate_user_permission)):
    
    return {"id": authenticated_user["id"], "name": authenticated_user["name"], "age": authenticated_user["age"], 
            "email": authenticated_user["email"], "active": authenticated_user["active"], "roles": authorized_user["roles"], 
            "permissions": authorized_user["permissions"]}

@router.get(
        "/{id}", 
        response_model=UserResponse, 
        responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}, 403: {"model": ErrorResponse}})
def get_user(
    id: int, 
    current_user = Depends(validate_user_permission), 
    connection: psycopg.Connection = Depends(get_connection, scope="function")):

    return user_service.get_user(id, current_user, connection)

@router.get("/{id}/roles", response_model= UserRoleInfo, responses= {403: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
def get_user_roles(id: int, current_user = Depends(validate_user_permission), connection=Depends(get_connection, scope="function")):
    return user_service.get_user_roles(id, current_user, connection)

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED, responses={409: {"model": ErrorResponse}})
def register_user(user: NewUser, connection: psycopg.Connection = Depends(get_connection)):
    row = user_service.post_user(user, connection)
    return row

@router.post("/auth/login", response_model=UserSessionResponse, responses={401: {"model": ErrorResponse}})
def authenticate_user_login(
    user: UserLogin, 
    response: Response, 
    connection: psycopg.Connection = Depends(get_connection, scope="function")):

    row = user_service.authenticate_user_login(user, connection)
    session_id = row["session_id"]
    response.set_cookie(key="session_id",value=session_id, httponly=True, samesite="lax", secure=False, max_age=2592000)
    return row

@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def user_logout(
    response: Response, 
    session_id: str|None = Cookie(default=None), 
    connection: psycopg.Connection = Depends(get_connection, scope="function")):
    
    response.delete_cookie(key="session_id")
    user_service.user_logout(session_id, connection)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response

@router.patch("/admin/modifyuserrole", 
              status_code=status.HTTP_200_OK, 
              responses={401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}, 404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 409: {"model": ErrorResponse}})
def modify_user_role(
    user: UserRole,
    current_user = Depends(validate_user_permission), 
    connection: psycopg.Connection = Depends(get_connection, scope="function")):

    return user_service.modify_user_role(user, current_user, connection)

@router.patch(
        "/change-status", 
        response_model=UserResponse, 
        responses={401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
def modify_user_status(
    user: UserStatus, 
    current_user = Depends(validate_user_permission), 
    connection: psycopg.Connection = Depends(get_connection, scope="function")):

    return user_service.modify_user_status(user, current_user, connection)

@router.put(
        "/{id}", 
        response_model=UserResponse, 
        responses={401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}, 404: {"model": ErrorResponse}})
def update_user(
    user: ExistingUser, 
    id: int, 
    current_user = Depends(validate_user_permission), 
    connection: psycopg.Connection = Depends(get_connection, scope="function")):

    return user_service.update_user(user, id, current_user, connection)

@router.delete(
        "/{id}", 
        response_model=UserResponse, 
        responses={401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}, 404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}})
def delete_user(
    id: int, 
    current_user = Depends(validate_user_permission), 
    connection: psycopg.Connection = Depends(get_connection, scope="function")):

    return user_service.delete_user(id, current_user, connection)




    
