from . import user_repository
from .exceptions import (ActiveUserDeletionError, UserNotFoundError, UserEmailAlreadyExistsError, 
InvalidEmailPasswordError, InvalidSessionError, UserPermissionDeniedError, UserRoleDoesNotExistError,
UserRoleAlreadyExistsError, LastAdminRoleDeletionError, LastUserRoleDeletionError, LastAdminDeactivationError)
from .schemas import NewUser, ExistingUser, UserToCreate, UserLogin, UserRole, UserStatus
from pwdlib import PasswordHash
import psycopg
import secrets

password_hash = PasswordHash.recommended()

def get_user(id: int, current_user, connection: psycopg.Connection):
    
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

def get_user_roles(id: int, current_user, connection: psycopg.Connection):
    permissions = current_user["permissions"]

    if "view_all_users_profile" in permissions:
        roles = []
        rows = user_repository.get_user_role(id, connection)
        if rows:
            for row in rows:
                roles.append(row["name"])
            return {"id": id, "roles": roles}
        raise UserNotFoundError
    raise UserPermissionDeniedError

def delete_user(id: int, current_user, connection: psycopg.Connection):
    row = user_repository.get_user(id, connection)
    permissions = current_user["permissions"]

    if "delete_users" in permissions:
        if row:
            user_id = row["id"]
            roles = user_repository.get_user_role(user_id, connection)
            if "admin" in [role["name"] for role in roles]:
                count = user_repository.get_count_admin_role(connection)
                if count["admin"] >= 1:       
                    if row["active"] == False:
                        return user_repository.delete_user(id, connection)
                    raise ActiveUserDeletionError
                raise LastAdminRoleDeletionError
            elif row["active"] == False:
                return user_repository.delete_user(id, connection)
            raise ActiveUserDeletionError
        raise UserNotFoundError
    raise UserPermissionDeniedError


def update_user(user: ExistingUser, id: int, current_user, connection: psycopg.Connection):
    user_exists = user_repository.get_user(id, connection)
    
    if not user_exists:
        raise UserNotFoundError

    permissions = current_user["permissions"]
    user_id = current_user["user_id"]

    if user_id == id:
        if "update_own_profile" in permissions:
            return user_repository.update_user(user, id, connection)
    elif user_id != id:
        if "update_user_info" in permissions:
            return user_repository.update_user(user, id, connection)
    raise UserPermissionDeniedError

def get_users(current_user, connection: psycopg.Connection, active: bool|None = None):
    permissions = current_user["permissions"]

    if "view_all_users_profile" in permissions:
        rows = user_repository.get_users(connection, active)
        users = []
        if rows:
            for row in rows:
                found = False
                roles = []
                roles.append(row["role"])
                user = {}
                user.update({"id": row["user_id"], "name": row["name"], "age": row["age"], "email": row["email"], 
                        "active": row["active"], "roles": roles})
                for u in users:
                    if u["id"] == user["id"]:
                        u["roles"].extend(user["roles"])
                        found = True
                if not found:
                    users.append(user)
        return users
    raise UserPermissionDeniedError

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
    user_repository.update_user_session(session_id, connection)
    return {
        "message": "Logout successful"
    }

def modify_user_role(user: UserRole, current_user, connection: psycopg.Connection):

    permissions = current_user["permissions"]

    if "modify_user_roles" in permissions:
        operation_to_perform = user.operation
        user_id_to_modify = user.id
        role_to_assign = user.role

        user_exists = user_repository.get_user(user_id_to_modify, connection)
        if not user_exists:
            raise UserNotFoundError

        user_role = user_repository.get_role_id(role_to_assign, connection)   
        role_id = user_role["role_id"]
    
        if operation_to_perform == "add":
            try:
                user_repository.create_user_role(user_id_to_modify, role_id, connection)
                return {"message": "User role added"}
            except psycopg.errors.UniqueViolation:
                raise UserRoleAlreadyExistsError
            
        elif operation_to_perform == "delete":
            if role_to_assign == "admin":
                count = user_repository.get_count_admin_role(connection)
                if count["admin"] > 1:
                    row = user_repository.delete_user_role(user_id_to_modify, role_id, connection)
                    if row:
                        return {"message": "User role deleted"}
                    raise UserRoleDoesNotExistError
                else:
                    raise LastAdminRoleDeletionError
            else:
                count = user_repository.get_user_role(user_id_to_modify, connection)
                if len(count) > 1:
                    row = user_repository.delete_user_role(user_id_to_modify, role_id, connection)
                    if row:
                        return {"message": "User role deleted"}
                    raise UserRoleDoesNotExistError
                raise LastUserRoleDeletionError
    raise UserPermissionDeniedError

def modify_user_status(user: UserStatus, current_user, connection: psycopg.Connection):
    
    permissions = current_user["permissions"]

    if "deactivate_users" in permissions:
        user_to_modify = user.id
        row = user_repository.get_user(user_to_modify, connection)
        
        if not row:
            raise UserNotFoundError

        if user.status == "reactivate":
            status = True
        elif user.status == "deactivate":
            user_roles = user_repository.get_user_role(user_to_modify, connection)
            if "admin" in [role["name"] for role in user_roles]:
                role_count = user_repository.get_count_admin_role(connection)
                if role_count["admin"] > 1:
                    status = False
                else:
                    raise LastAdminDeactivationError
            status = False           
        return user_repository.update_user_status(user_to_modify, status, connection)
    raise UserPermissionDeniedError
    
def check_active_session(session_id: str|None, connection: psycopg.Connection):
    row = user_repository.get_active_session(session_id, connection)
    if row:
        user_id = row["user_id"]
        return user_repository.get_user(user_id, connection)
    raise InvalidSessionError



