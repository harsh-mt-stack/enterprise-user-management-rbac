from . import user_repository
from .exceptions import UserActiveError, UserNotFoundError, UserEmailAlreadyExistsError, InvalidEmailPasswordError
from .schemas import NewUser, ExistingUser, UserToCreate, UserLogin
from pwdlib import PasswordHash
import psycopg

password_hash = PasswordHash.recommended()

def get_user(id: int, connection: psycopg.Connection):
    row = user_repository.get_user(id, connection)
    if row:
        return row
    else:
        raise UserNotFoundError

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
        return user_repository.post_user(new_user, connection)
    except psycopg.errors.UniqueViolation:
        raise UserEmailAlreadyExistsError

def authenticate_user_login(user: UserLogin, connection: psycopg.Connection):
    row = user_repository.get_user_login(user.email, connection)
    if row:
        hashed_password = row["password_hash"]
        user_id = row["id"]
        if (password_hash.verify(user.password, hashed_password)):
            return user_repository.get_user(user_id, connection)
    raise InvalidEmailPasswordError

def get_message():
    return "Hello from dependency"
    




