from . import user_repository
from .exceptions import (UserActiveError, UserNotFoundError, UserEmailAlreadyExistsError, 
InvalidEmailPasswordError, InvalidSessionError, UserPermissionDeniedError)
from .schemas import NewUser, ExistingUser, UserToCreate, UserLogin
from pwdlib import PasswordHash
import psycopg
import secrets
from fastapi import HTTPException

password_hash = PasswordHash.recommended()

def get_user(id: int, connection: psycopg.Connection, current_user):
    
    user_id = current_user["user_id"]
    user_permissions = current_user["permissions"]

    if "view_own_profile" in user_permissions:
        if user_id == id:
            row = user_repository.get_user(id, connection)
            if row:
                return row
            raise UserNotFoundError

    if "view_all_users_profile" in user_permissions:
        row = user_repository.get_user(id, connection)
        if row:
            return row
        raise UserNotFoundError
    
    raise UserPermissionDeniedError


def delete_user(id: int, connection: psycopg.Connection):
    row = get_user(id, connection)

    if row["active"] == False:
        return user_repository.delete_user(id, connection)
    else:
        raise UserActiveError

def update_user(user: ExistingUser, id: int, connection: psycopg.Connection):
    get_user(id, connection)
    return user_repository.update_user(user, id, connection)

def get_users(connection: psycopg.Connection):
    return user_repository.get_users(connection)

def post_user(user: NewUser, connection: psycopg.Connection):
    hashed = password_hash.hash(user.password)
    new_user = UserToCreate(
        name=user.name, 
        age=user.age, 
        email=user.email, 
        password_hash=hashed
    )
    try:
        created_user = user_repository.post_user(new_user, connection)
        user_id = created_user["id"]
        user_repository.create_user_role(user_id, 1, connection)
        return {"id": user_id, "name": user.name, "age": user.age, "email": user.email, "active": created_user["active"], "role": "user"}
    except psycopg.errors.UniqueViolation:
        raise UserEmailAlreadyExistsError

def authenticate_user_login(user: UserLogin, connection: psycopg.Connection):
    row = user_repository.get_user_login(user.email, connection)
    if row:
        hashed_password = row["password_hash"]
        user_id = row["id"]
        if (password_hash.verify(user.password, hashed_password)):
            session_id = secrets.token_urlsafe(32)
            return user_repository.create_session(user_id, session_id, connection) 
    raise InvalidEmailPasswordError

def user_logout(session_id: str|None, connection: psycopg.Connection):
    user_repository.delete_user_session(session_id, connection)
    return {
        "message": "Logout successful"
    }
    
def check_active_session(session_id: str|None, connection: psycopg.Connection):
    row = user_repository.get_active_session(session_id, connection)
    if row:
        user_id = row["user_id"]
        return user_repository.get_user(user_id, connection)
    raise InvalidSessionError

def get_message():
    return "Hello from dependency"
    




