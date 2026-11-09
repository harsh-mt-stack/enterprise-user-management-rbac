from app.database import get_connection
import secrets

def main():
    session_id = secrets.token_urlsafe(32)
    print(session_id)

def create_schema():
    generator = get_connection()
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

if __name__ == "__main__":
    main()
