from .database import get_connection
from psycopg.rows import dict_row
from .schemas import NewUser, ExistingUser, UserToCreate, UserStatus
import psycopg
import os
from datetime import datetime

def get_user(id: int, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("SELECT * FROM users WHERE id = %s",(id,)).fetchone()
    return row
'''
def get_users(connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        rows = cursor.execute("SELECT id, name, age, email, active FROM users").fetchall()
    return rows
'''

def get_users(connection: psycopg.Connection, active: bool|None=None):
    with connection.cursor(row_factory=dict_row) as cursor:
        rows = cursor.execute("""
            SELECT users.id AS user_id, users.name AS name, users.age AS age, users.email AS email, 
            users.active AS active, roles.name AS role
            FROM users
            LEFT JOIN users_roles
                ON users_roles.user_id = users.id
            LEFT JOIN roles
                ON users_roles.role_id = roles.id
            WHERE (%s::boolean IS NULL or users.active = %s)
        """, (active,active)).fetchall()
    return rows

def get_user_login(email: str, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("SELECT id, password_hash FROM users WHERE email = %s", (email,)).fetchone()
    return row

def get_active_session(session_id: str, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            SELECT user_id 
            FROM user_sessions
            INNER JOIN users
                ON user_sessions.user_id = users.id
            WHERE session_id = %s AND expiry_on > CURRENT_TIMESTAMP AND deactivated_on IS NULL AND users.active = TRUE
        """, (session_id,)
        ).fetchone()
    return row

def get_user_role(user_id: int, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        rows = cursor.execute("""
            SELECT roles.name AS name
            FROM roles 
            INNER JOIN users_roles
                ON roles.id = users_roles.role_id
            WHERE users_roles.user_id = %s
            """, (user_id,)).fetchall()
    return rows

def get_user_permissions(user_id: int, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        rows = cursor.execute("""
            SELECT DISTINCT permissions.name AS permissions, roles.name AS roles
            FROM permissions
            INNER JOIN roles_permissions
                ON permissions.id = roles_permissions.permission_id
            INNER JOIN users_roles
                ON users_roles.role_id = roles_permissions.role_id
            INNER JOIN roles
                ON roles.id = users_roles.role_id
            WHERE users_roles.user_id = %s
        """, (user_id,)).fetchall()
    return rows

def get_count_admin_role(connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        rows = cursor.execute("""
        SELECT COUNT(*) AS admin 
        FROM users_roles
        INNER JOIN roles
            ON users_roles.role_id = roles.id 
        WHERE roles.name = 'admin'
        """).fetchone()
    return rows

def get_role_id(role: str, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("SELECT id AS role_id FROM roles WHERE name = %s", (role,)).fetchone()
    return row

def post_user(new_user: UserToCreate, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            INSERT INTO users(name, age, email, password_hash)
            VALUES(%s,%s,%s,%s)
            RETURNING *
        """,(new_user.name, new_user.age, new_user.email, new_user.password_hash)).fetchone()
    return row

def create_session(user_id: int, session_id: str, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            INSERT INTO user_sessions(user_id, session_id)
            VALUES(%s,%s)
            RETURNING *
    """, (user_id, session_id)).fetchone()
    return row

def create_user_role(user_id: int, role_id: int, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            INSERT INTO users_roles(user_id, role_id)
            VALUES(%s,%s)
            RETURNING *
    """, (user_id, role_id)).fetchone()
    return row

def update_user(user: ExistingUser, id: int, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            UPDATE users
            SET name = %s, age = %s
            WHERE id = %s
            RETURNING *
        """,(user.name, user.age, id)).fetchone()
    return row

def update_user_status(id: int, status: bool, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            UPDATE users
            SET active = %s
            WHERE id = %s
            RETURNING *
    """, (status, id)).fetchone()
    return row

def delete_user(id: int, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            DELETE FROM users
            WHERE id = %s
            RETURNING *
        """, (id,)).fetchone()
    return row

def update_user_session(session_id: str|None, connection: psycopg.Connection):
    with connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            UPDATE user_sessions 
            SET deactivated_on = CURRENT_TIMESTAMP
            WHERE session_id = %s AND deactivated_on IS NULL
            RETURNING *
        """, (session_id,)).fetchone()
    return row

def delete_user_role(user_id: int, role_id: int, connection: psycopg.Connection):
    with connection.cursor() as cursor:
        row = cursor.execute("""
            DELETE FROM users_roles
            WHERE user_id = %s AND role_id = %s
            RETURNING *
    """, (user_id, role_id)).fetchone()
    return row
