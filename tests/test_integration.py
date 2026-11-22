from fastapi.testclient import TestClient
from app.main import app
import pytest
from app.database import get_connection, create_connection
from app.user_authentication import validate_user_permission
from dotenv import load_dotenv
import os
import psycopg
from psycopg.rows import dict_row

load_dotenv("./.env")

test_db_name = os.getenv("TEST_DB_NAME")

@pytest.fixture
def get_client():

    app.dependency_overrides[get_connection] = override_get_connection

    client_ids = []
    with TestClient(app) as client:
        yield client, client_ids

    app.dependency_overrides.pop(get_connection, None)

    generator = override_get_connection()
    connection: psycopg.Connection = next(generator)
    try:
        with connection.cursor() as cursor:
            cursor.executemany("DELETE FROM users WHERE id = %s",((client_id,) for client_id in client_ids))
    except Exception as exc:
        generator.throw(exc)
    else:
        try:
            next(generator)
        except StopIteration:
            pass

def override_get_connection():
    yield from get_connection(test_db_name)

def override_validate_user_permission():
    return {"user_id": 27, "roles": {"admin"}, 
            "permissions": {"view_all_users_profile", "delete_users", "update_user_info", "deactivate_users"}}

def test_create_user_via_API(get_client):

    client, client_ids = get_client
    response = client.post("/users/", json={"name": "Ankit Saxena", "age": 34, "email": "ankit@gmail.com", "password": "somestring"})
    contents = response.json()
    client_ids.append(contents["id"])

    assert response.status_code == 201
    assert contents["name"] == "Ankit Saxena"
    assert contents["age"] == 34
    assert contents["email"] == "ankit@gmail.com"
    assert contents["active"] is True
    assert isinstance(contents["id"], int)

def test_deactivate_user_via_API(get_client):

    generator = get_connection(test_db_name)
    connection = next(generator)

    try:
        with connection.cursor(row_factory=dict_row) as cursor:
            row = cursor.execute("""
                INSERT INTO users(name, age, email, password_hash)
                VALUES(%s,%s,%s,%s)
                RETURNING *
            """, ("Ankit", 34, "ankit@gmail.com", "somestring")).fetchone()
    except Exception as exc:
        generator.throw(exc)
    else:
        try:
            next(generator)
        except StopIteration:
            pass

    user_id = row["id"]

    client, client_ids = get_client
    client_ids.append(user_id)

    app.dependency_overrides[validate_user_permission] = override_validate_user_permission
    try:
        response = client.patch("/users/change-status", json={"id": user_id, "status": "deactivate"})
    finally:
        app.dependency_overrides.pop(validate_user_permission, None)

    contents = response.json()

    assert contents["name"] == "Ankit"
    assert contents["age"] == 34
    assert contents["id"] == user_id
    assert contents["active"] is False
    assert contents["email"] == "ankit@gmail.com"
    assert response.status_code == 200

def test_delete_last_admin_user(get_client):

    with create_connection(test_db_name) as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            row = cursor.execute("""
                INSERT INTO users(name, age, email, password_hash)
                VALUES(%s,%s,%s,%s)
                RETURNING id
            """, ("Ankit", 34, "ankit@gmail.com", "somestring")).fetchone()

            user_id = row["id"]

            cursor.execute("""
                INSERT INTO users_roles(user_id, role_id)
                VALUES(%s,%s)    
            """, (user_id, 3))
    
    client, client_ids = get_client
    client_ids.append(user_id)

    app.dependency_overrides[validate_user_permission] = override_validate_user_permission
    try:
        response = client.delete(f"/users/{user_id}")
    finally:
        app.dependency_overrides.pop(validate_user_permission, None)

    contents = response.json()

    assert response.status_code == 422
    assert contents["error"]["code"] == "LAST_ADMIN_ROLE_DELETION"
    assert contents["error"]["message"] == "Last admin user remaining cannot be deleted"

    with create_connection(test_db_name) as new_connection:
        with new_connection.cursor(row_factory=dict_row) as cursor:
            row = cursor.execute("""
                SELECT users.name AS name, users.age AS age, users.email as email, users.active AS active,
                        roles.name as role 
                FROM users 
                INNER JOIN users_roles
                    ON users.id = users_roles.user_id
                INNER JOIN roles
                    ON roles.id = users_roles.role_id
                WHERE users.id=%s
            """,(user_id,)).fetchone()

    assert row["name"] == "Ankit"
    assert row["age"] == 34
    assert row["email"] == "ankit@gmail.com"
    assert row["active"] is True
    assert row["role"] == "admin"
    assert row is not None




    
    


    


