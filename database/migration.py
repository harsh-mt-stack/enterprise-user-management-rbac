from app.database import get_connection
from dotenv import load_dotenv
import os

load_dotenv("./.env")

db_name = os.getenv("DB_NAME")
test_db_name = os.getenv("TEST_DB_NAME")

def main():
    create_schema(db_name)
    initiate_database(db_name)
    if test_db_name and test_db_name != db_name:
        create_schema(test_db_name)
        initiate_database(test_db_name)


def create_schema(database_name):
    generator = get_connection(database_name)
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

def initiate_database(database_name):
    generator = get_connection(database_name)
    connection = next(generator)

    values = [(1,1),(1,3),(2,1),(2,2),(2,3),(2,4),(3,1),(3,2),(3,3),(3,4),(3,5),(3,6),(3,7)]

    permission_values = ["view_own_profile", "view_all_users_profile", "update_own_profile", "update_user_info", "delete_users", "deactivate_users", "modify_user_roles"]
    roles = ["user", "support_agent", "admin"]

    try: 
        with connection.cursor() as cursor:
            cursor.executemany("""
                INSERT INTO permissions(name)
                VALUES(%s)
                ON CONFLICT (name) DO NOTHING
            """, ((permission,) for permission in permission_values))

            cursor.executemany("""
                INSERT INTO roles(name)
                VALUES(%s)
                ON CONFLICT (name) DO NOTHING
            """, ((role,) for role in roles))

            cursor.executemany("""
                INSERT INTO roles_permissions(role_id, permission_id)
                VALUES(%s,%s)
                ON CONFLICT (role_id, permission_id) DO NOTHING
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
