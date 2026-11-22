from app.database import get_connection
from psycopg.rows import dict_row
from dotenv import load_dotenv
import os

load_dotenv("./.env")

test_db_name = os.getenv("TEST_DB_NAME")

def main():
    ...


def create_schema():
    generator = get_connection(test_db_name)
    connection = next(generator)

    try:
        with open("database/schema.sql") as inputfile:
            sql_script = inputfile.read()

            with connection.cursor() as cursor:
                cursor.execute(sql_script)
    except Exception as exc:
        generator.throw(exc)
    else:
        try:
            next(generator)
        except StopIteration:
            pass

def initiate_database():
    generator = get_connection(test_db_name)
    connection = next(generator)

    values = [(1,1),(1,3),(2,1),(2,2),(2,3),(2,4),(3,1),(3,2),(3,3),(3,4),(3,5),(3,6),(3,7)]

    permission_values = ["view_own_profile", "view_all_users_profile", "update_own_profile", "update_user_info", "delete_users", "deactivate_users", "modify_user_roles"]
    placeholders = ",".join("(%s)" for _ in permission_values)

    roles = ["user", "support_agent", "admin"]

    try: 
        with connection.cursor() as cursor:
            cursor.executemany("""
                INSERT INTO permissions(name)
                VALUES(%s)
            """, ((permission,) for permission in permission_values))

            cursor.executemany("""
                INSERT INTO roles(name)
                VALUES(%s)
            """, ((role,) for role in roles))

            cursor.executemany("""
                INSERT INTO roles_permissions(role_id, permission_id)
                VALUES(%s,%s)
            """, (value for value in values))
    except Exception as exc:
            generator.throw(exc)
    else:
        try:
            next(generator)
        except StopIteration:
            pass


if __name__ == "__main__":
    main()

'''
# INSERTING PERMISSIONS IN THE PERMISSIONS TABLE

values = ["view_own_profile", "view_all_users_profile", "update_own_profile", "update_user_info", "delete_users", "deactivate_users"]
placeholders = ",".join("(%s)" for _ in values)

# INSERTING ROLES AND THEIR ASSOCIATED PERMISSIONS

values = [(1,1),(1,3),(2,1),(2,2),(2,3),(2,4),(3,1),(3,2),(3,3),(3,4),(3,5),(3,6),(3,7)]

cursor.executemany("""
    INSERT INTO roles_permissions(role_id, permission_id)
    VALUES(%s,%s)
""", (value for value in values))

# INSERTING ROLES FOR THE EXISTING USERS

with connection.cursor(row_factory=dict_row) as cursor:
    rows = cursor.execute("SELECT id FROM users").fetchall()
    placeholders = ",".join("(%s,1)" for _ in rows)
    cursor.execute(f"""
        INSERT INTO users_roles(user_id, role_id)
        VALUES {placeholders}
    """, tuple(row["id"] for row in rows))
    
'''