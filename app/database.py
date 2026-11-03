from dotenv import load_dotenv
import os 
import psycopg

load_dotenv("./.env")

db_name = os.getenv("DB_NAME")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_user = os.getenv("DB_USER")

def get_connection():
    connection = psycopg.connect(f"dbname={db_name} password={db_password} host={db_host} user={db_user} port={db_port}")
    try:
        yield connection
        connection.commit()
    except:
        connection.rollback()
        raise
    finally:
        connection.close()
