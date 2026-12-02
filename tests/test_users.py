from fastapi.testclient import TestClient
from app.main import app
from app.user_authentication import validate_user_session, validate_user_permission, get_connection
import pytest
from unittest.mock import Mock, patch
from app import user_service
from app.exceptions import ActiveUserDeletionError, LastAdminRoleDeletionError, UserEmailAlreadyExistsError

@pytest.fixture(scope="module")
def initialize_client():
    with TestClient(app) as client:
        yield client

@pytest.fixture
def authenticated_client(initialize_client):
    app.dependency_overrides[validate_user_session] = override_validate_user_session

    yield initialize_client 

    app.dependency_overrides.clear()

@pytest.fixture
def authorized_client(initialize_client):
    app.dependency_overrides[validate_user_permission] = override_validate_user_permission

    yield initialize_client

    app.dependency_overrides.pop(validate_user_permission, None)

@pytest.fixture
def unauthorized_client(initialize_client):
    app.dependency_overrides[validate_user_permission] = override_validate_user_permission_unauthorized

    yield initialize_client

    app.dependency_overrides.pop(validate_user_permission, None)

def override_validate_user_session():
    return {"id": 27, "name": "Harsh Saxena", "age": 36, "email": "xyz@gmail.com" , "active": True}

def override_validate_user_permission():
    return {"user_id": 27, "roles": ["admin"], 
            "permissions": ["view_all_users_profile", "delete_users", "update_user_info", "deactivate_users"]}

def override_validate_user_permission_unauthorized():
    return {"user_id": 31, "roles": ["user"], "permissions": ["view_own_profile"]}

def test_session_authentication(initialize_client):
    
    response = initialize_client.get("/users/auth/me")
    assert response.status_code == 401

def test_override_validate_user_session(authenticated_client):
        
    response = authenticated_client.get("/users/auth/me")
    assert response.status_code == 200

'''
def test_get_users(authorized_client):

    response = authorized_client.get("/users/")
    contents = response.json()
    assert response.status_code == 200
    assert len(contents) >= 1
    assert isinstance(contents, list)
    assert any(user["id"] == 27 and user["name"] == "Harsh Saxena" for user in contents)
'''

def test_get_user_id(authorized_client):

    response = authorized_client.get("/users/1")
    assert response.status_code == 200
    contents = response.json()
    assert contents["id"] == 1
    assert contents["name"] == "Harsh"
    assert contents["age"] == 36
    assert contents["email"] == "MyEmail123@gmail.com"
    assert contents["active"] == True

def test_non_existent_user(authorized_client):

    response = authorized_client.get("/users/999")
    assert response.status_code == 404
    contents = response.json()
    assert contents["error"]["code"] == "USER_NOT_FOUND"
    assert contents["error"]["message"] == "User not found"

def test_authenticated_user_not_authorized(unauthorized_client):

    response = unauthorized_client.get("/users/5")
    assert response.status_code == 403
    contents = response.json()
    assert contents["error"]["code"] == "USER_PERMISSION_DENIED"
    assert contents["error"]["message"] == "You do not have permission to access this resource."

def test_create_user(initialize_client):

    with (
        patch("app.user_service.user_repository.post_user") as mock_post_user,
        patch("app.user_service.user_repository.create_user_role") as mock_create_user_role
    ):
        mock_post_user.return_value = {"id": 40, "name": "Omen Saxena", "age": 30, "email": "omensaxena@gmail.com", "active": True}
        mock_create_user_role.return_value = {"user_id": 40, "role_id": 1}

        app.dependency_overrides[get_connection] = override_get_connection
        try:
            response = initialize_client.post("/users/", 
                json={"name": "Omen Saxena", "age": 30, "email": "omensaxena@gmail.com", "password": "something123"})
        finally:
            app.dependency_overrides.pop(get_connection, None)

        assert response.status_code == 201
        contents = response.json()
        assert contents["id"] == 40
        assert contents["name"] == "Omen Saxena"
        assert contents["age"] == 30
        assert contents["email"] == "omensaxena@gmail.com"
        assert contents["active"] == True
        mock_post_user.assert_called_once()
        mock_create_user_role.assert_called_once_with(40,1,None)

def override_get_connection():
    return None

def test_create_invalid_user(initialize_client):

    with patch("app.users.user_service.post_user") as mock_post_user:
        response = initialize_client.post("/users/", 
            json={"name": "Omen Saxena", "age": -30, "email": "omensaxena@gmail.com", "password": "something123"})

        assert response.status_code == 422
        mock_post_user.assert_not_called()
        contents = response.json()
        print(contents)

def test_create_new_user_existing_email(initialize_client):

    with (
        patch("app.user_service.user_repository.post_user") as mock_post_user,
        patch("app.user_service.user_repository.create_user_role") as mock_create_user_role
    ):
        mock_post_user.side_effect = UserEmailAlreadyExistsError

        app.dependency_overrides[get_connection] = override_get_connection
        try:
            response = initialize_client.post("/users/",
                    json = {"name": "Jade Roberts", "age": 34, "email": "har122@gmail.com", "password": "something123"})
        finally:
            app.dependency_overrides.pop(get_connection, None)

        assert response.status_code == 409
        mock_create_user_role.assert_not_called()
        contents = response.json()
        print(contents)

def test_modify_user_status(authorized_client):

    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.update_user_status") as mock_update_user_status
    ):
        mock_get_user.return_value = {"id": 31, "name": "Ankita Saxena", "age": 37, "email": "xyz@gmail.com", "active": False}
        mock_update_user_status.return_value = {"id": 31, "name": "Ankita Saxena", "age": 37, "email": "xyz@gmail.com", "active": True}

        app.dependency_overrides[get_connection] = override_get_connection
        try:
            response = authorized_client.patch("/users/change-status", 
                    json={"id": 31, "status": "reactivate"})
        finally:
            app.dependency_overrides.pop(get_connection,None)

        assert response.status_code == 200
        mock_get_user.assert_called_once_with(31,None)
        mock_update_user_status.assert_called_once_with(31,True,None)

def test_delete_user(authorized_client):

    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.get_user_role") as mock_get_user_role,
        patch("app.user_service.user_repository.get_count_admin_role") as mock_get_count_admin_role,
        patch("app.user_service.user_repository.delete_user") as mock_delete_user
    ):
        mock_get_user.return_value = {"id": 5, "name": "Falhana", "age": 35, "email": "yahho@gmail.com", "active": True}
        mock_get_user_role.return_value = [{"name": "user"}]
        mock_get_count_admin_role.return_value = {"admin": 5}

        app.dependency_overrides[get_connection] = override_get_connection
        try:
            response = authorized_client.delete("/users/5")
        finally:
            app.dependency_overrides.pop(get_connection,None)

        assert response.status_code == 422
        contents = response.json()
        assert contents["error"]["code"] == "ACTIVE_USER_DELETION"
        assert contents["error"]["message"] == "Active user cannot be deleted"
        mock_get_count_admin_role.assert_not_called()
        mock_delete_user.assert_not_called() 

def test_get_users(authorized_client):
    app.dependency_overrides[get_connection] = override_get_connection
    with (
        patch("app.user_service.user_repository.get_users") as mock_get_users
    ):
        mock_get_users.return_value = [
            {"user_id": 27, "name": "harsh", "age": 36, "email": "harsh30122@gmail.com", "active": True, "role": "user"},
            {"user_id": 27, "name": "harsh", "age": 36, "email": "harsh30122@gmail.com", "active": True, "role": "admin"},
            {"user_id": 30, "name": "dudu", "age": 36, "email": "dudu@gmail.com", "active": True, "role": "support_agent"}
        ]

        try:
            response = authorized_client.get("/users/?active=true")
        finally:
            app.dependency_overrides.pop(get_connection, None)

    contents = response.json()
    print(contents)
    assert len(contents) == 2
    assert response.status_code == 200
    assert isinstance(contents, list)

    user_27 = next(user for user in contents if user["id"] == 27)
    assert user_27["roles"] == ["user", "admin"]
    assert user_27["id"] == 27
    assert user_27["name"] == "harsh"
