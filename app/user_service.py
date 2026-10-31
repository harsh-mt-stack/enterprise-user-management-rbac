from . import user_repository
from .exceptions import UserActiveError, UserNotFoundError
from .schemas import NewUser, ExistingUser

def get_user(id: int):
    row = user_repository.get_user(id)
    if row:
        return row
    else:
        raise UserNotFoundError

def delete_user(id: int):
    row = get_user(id)

    if row["active"] == False:
        return user_repository.delete_user(id)
    else:
        raise UserActiveError

def update_user(user: ExistingUser, id: int):
    get_user(id)
    return user_repository.update_user(user, id)

def get_users():
    return user_repository.get_users()

def post_user(user: NewUser):
    return user_repository.post_user(user)
    




