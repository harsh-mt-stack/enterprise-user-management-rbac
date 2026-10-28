from dotenv import load_dotenv
import os
from app.database import get_connection

load_dotenv("./.env")

db_name = os.getenv("DB_NAME")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_user = os.getenv("DB_USER")

connection = get_connection()
cursor = connection.cursor()

rows = cursor.execute("SELECT * FROM users").fetchall()

print(rows)

cursor.close()
connection.close()