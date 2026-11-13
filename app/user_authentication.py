import psycopg
from . import user_service
from . import user_repository
from fastapi import Depends, Cookie
from .database import get_connection
from .exceptions import InvalidSessionError

def validate_user_session(
        session_id: str|None = Cookie(default=None), 
        connection: psycopg.Connection = Depends(get_connection, scope="function")):
    
    return user_service.check_active_session(session_id, connection)
   
    
def validate_user_permission(
        current_user = Depends(validate_user_session), 
        connection: psycopg.Connection = Depends(get_connection, scope="function")):

    user_id = current_user["id"]
    rows = user_repository.get_user_permissions(user_id, connection)
    user_permissions = []
    user_roles = []
    for row in rows:
        user_permissions.append(row["permissions"])
        user_roles.append(row["roles"])

    return {"user_id": user_id, "roles": user_roles, "permissions": user_permissions}


