from .database import get_connection
from psycopg.rows import dict_row
from .schemas import User

def get_user(id: int):
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            row = cursor.execute("SELECT * FROM users WHERE id = %s",(id,)).fetchone()
    return row

def get_users():
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            rows = cursor.execute("SELECT * FROM users").fetchall()
    return rows

def post_user(user: User):
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            row = cursor.execute("""
                INSERT INTO users(name, age)
                VALUES(%s,%s)
                RETURNING *
            """,(user.name, user.age)).fetchone()
    return row

def update_user(user: User, id: int):
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            row = cursor.execute("""
                UPDATE users
                SET name = %s, age = %s
                WHERE id = %s
                RETURNING *
            """,(user.name, user.age, id)).fetchone()
    return row

def delete_user(id: int):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            row = cursor.execute("""
                DELETE FROM users
                WHERE id = %s
                RETURNING *
            """, (id,)).fetchone()
    return row
