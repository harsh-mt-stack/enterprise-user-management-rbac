from dotenv import load_dotenv
import os 
import psycopg

load_dotenv("./.env") 

database_url = os.getenv("DATABASE_URL")
db_name = os.getenv("DB_NAME")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_user = os.getenv("DB_USER")

def create_connection(db_name=db_name):
    if database_url and db_name == os.getenv("DB_NAME"):
        return psycopg.connect(database_url)
    return psycopg.connect(dbname=db_name, password=db_password, host=db_host, user=db_user, port=db_port)
        
def get_connection(db_name=db_name):
    connection = create_connection(db_name)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
