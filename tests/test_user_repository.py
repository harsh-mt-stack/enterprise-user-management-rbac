from app import user_repository
from app.database import get_connection, create_connection
from dotenv import load_dotenv
import os
from app.schemas import UserToCreate, ExistingUser
from pwdlib import PasswordHash
import psycopg
from psycopg.rows import dict_row
import pytest

load_dotenv("./.env")

test_db_name = os.getenv("TEST_DB_NAME")

@pytest.fixture
def initiate_connection():
    generator = get_connection(test_db_name)
    connection = next(generator)
    try:
        yield connection
    finally:
        connection.rollback()
        generator.close()

@pytest.fixture
def create_test_entries(initiate_connection):

    with initiate_connection.cursor(row_factory=dict_row) as cursor:
        cursor.executemany("""
            INSERT INTO users(name, age, email, password_hash)
            VALUES(%s,%s,%s,%s)
        """, (["Harsh", 36, "abc@gmail.com", "something"],["Daniela", 37, "bcd@gmail.com", "something"],
                ["Dada", 41, "cde@gmail.com", "something"]))
            
        rows = cursor.execute("SELECT * FROM users").fetchall()
    return rows

def test_post_user(initiate_connection):
    
    new_user = UserToCreate(name="Ankit Saxena", age=34, email="ankit@gmail.com", password_hash="somethingsomething")
    row = user_repository.post_user(new_user, initiate_connection)
    user_id = row["id"]

    assert row["name"] == "Ankit Saxena"
    assert row["active"] is True

    with initiate_connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,)).fetchone()

    assert row["age"] == 34
    assert row["email"] == "ankit@gmail.com"
    assert row["id"] == user_id
    assert isinstance(row["password_hash"], str)

def test_retrieve_existent_user(initiate_connection):

    with initiate_connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            INSERT INTO users(name, age, email, password_hash)
            VALUES(%s,%s,%s,%s)
            RETURNING *
        """, ("Ankit Saxena",34,"ankit@gmail.com","somethingsomething")).fetchone()

    user_id = row["id"]

    row = user_repository.get_user(user_id, initiate_connection)

    assert row["id"] == user_id
    assert row["name"] == "Ankit Saxena" 
    assert row["active"] is True
    assert row["age"] == 34
    assert row["email"] == "ankit@gmail.com"
    assert isinstance(row["password_hash"], str)

def test_retrieve_non_existent_user(initiate_connection):

    user_id = 999
    row = user_repository.get_user(user_id, initiate_connection)

    assert row is None

def test_retrieve_all_users(initiate_connection):

    with initiate_connection.cursor(row_factory=dict_row) as cursor:
        cursor.executemany("""
            INSERT INTO users(name, age, email, password_hash)
            VALUES(%s,%s,%s,%s)
        """, (["Harsh", 36, "abc@gmail.com", "something"],["Daniela", 37, "bcd@gmail.com", "something"],
              ["Dada", 41, "cde@gmail.com", "something"]))
        
    rows = user_repository.get_users(initiate_connection, True)
    
    assert rows[0]["name"] == "Harsh"
    assert rows[0]["age"] == 36
    assert rows[0]["email"] == "abc@gmail.com"    
    assert rows[1]["name"] == "Daniela"
    assert rows[1]["age"] == 37
    assert rows[1]["email"] == "bcd@gmail.com"    
    assert rows[2]["name"] == "Dada"
    assert rows[2]["age"] == 41
    assert rows[2]["email"] == "cde@gmail.com"   

def test_update_user_info(initiate_connection): 

    with initiate_connection.cursor(row_factory=dict_row) as cursor:
        row = cursor.execute("""
            INSERT INTO users(name, age, email, password_hash)
            VALUES(%s,%s,%s,%s)
            RETURNING *
        """, ("Ankit Saxena",34,"ankit@gmail.com","somestring")).fetchone()

    user_id = row["id"]
    user = ExistingUser(name="Ankit Ji Saxena", age=37)

    row = user_repository.update_user(user, user_id, initiate_connection)

    assert row["id"] == user_id
    assert row["name"] == "Ankit Ji Saxena"
    assert row["age"] == 37

def test_delete_user(create_test_entries, initiate_connection):

    rows = create_test_entries

    for row in rows:
        if row["name"] == "Dada":
            user_id = row["id"]

    row = user_repository.delete_user(user_id, initiate_connection)

    assert row["name"] == "Dada"
    assert row["age"] == 41
    assert row["email"] == "cde@gmail.com"

def test_duplicate_email(create_test_entries, initiate_connection):

    new_user = UserToCreate(name="Ankit Saxena", age=34, email="abc@gmail.com", password_hash="somestring")

    with pytest.raises(psycopg.errors.UniqueViolation):
        user_repository.post_user(new_user, initiate_connection)

def test_get_user_role(create_test_entries ,initiate_connection):

    rows = create_test_entries

    user_id = next((row["id"] for row in rows if row["name"] == "Harsh"), None)

    with initiate_connection.cursor() as cursor:
        cursor.execute("""
            INSERT INTO users_roles(user_id, role_id)
            VALUES(%s,%s)
        """,(user_id,1))

    rows = user_repository.get_user_role(user_id, initiate_connection)

    assert rows[0]["name"] == "user"
    assert user_id is not None

def test_get_user_permissions(create_test_entries ,initiate_connection):

    rows = create_test_entries
    
    user_id = next((row["id"] for row in rows if row["name"] == "Harsh"), None)

    with initiate_connection.cursor() as cursor:
        cursor.execute("""
            INSERT INTO users_roles(user_id, role_id)
            VALUES(%s,%s)
        """,(user_id,1))
    
    rows = user_repository.get_user_permissions(user_id, initiate_connection)

    permissions = [row["permissions"] for row in rows]

    assert "view_own_profile" in permissions
    assert "update_own_profile" in permissions

def test_get_users(create_test_entries, initiate_connection):

    rows = create_test_entries
    user_id_h = next((user["id"] for user in rows if user["name"] == "Harsh"), None)
    user_id_d = next((user["id"] for user in rows if user["name"] == "Daniela"), None)
    user_id_da = next((user["id"] for user in rows if user["name"] == "Dada"), None)      

    with initiate_connection.cursor() as cursor:
        cursor.executemany("""
            INSERT INTO users_roles(user_id, role_id)
            VALUES(%s,%s)
        """, ((user_id_h,1), (user_id_h,3), (user_id_d,1), (user_id_da,1), (user_id_da,2))
        )

    rows = user_repository.get_users(initiate_connection, True)
    assert len(rows) == 5 
    user_h = [user for user in rows if user["name"] == "Harsh"]
    assert {user["role"] for user in user_h} == {"admin", "user"} 
    user_d = [user for user in rows if user["name"] == "Daniela"]
    assert user_d[0]["role"] == "user"
    user_da = [user for user in rows if user["name"] == "Dada"]
    assert {user["role"] for user in user_da} == {"user", "support_agent"} 

