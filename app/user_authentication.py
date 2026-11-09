import psycopg
from . import user_service
from fastapi import Depends, Cookie
from .database import get_connection
from .exceptions import InvalidSessionError

def validate_user_session(
        session_id: str|None = Cookie(default=None), 
        connection: psycopg.Connection = Depends(get_connection, scope="function")):
    
    return user_service.check_active_session(session_id, connection)
   
    


