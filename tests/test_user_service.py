from app import user_service
from unittest.mock import patch, ANY
from app.exceptions import (
    ActiveUserDeletionError, LastAdminRoleDeletionError, UserNotFoundError, UserPermissionDeniedError,
    UserEmailAlreadyExistsError, InvalidEmailPasswordError, InvalidSessionError, UserRoleAlreadyExistsError)
import pytest
from app.schemas import NewUser, UserToCreate, ExistingUser, UserLogin, UserRole, UserStatus
import psycopg
from pwdlib import PasswordHash

def test_delete_non_active_admin_user():

    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.get_user_role") as mock_get_user_role,
        patch("app.user_service.user_repository.get_count_admin_role") as mock_get_count_admin_role,
        patch("app.user_service.user_repository.delete_user") as mock_delete_user
    ):
        mock_get_user.return_value = {"id": 23, "name": "Ankit Saxena", "age": 34, "email": "something@gmail.com", "active": False}
        mock_get_user_role.return_value = [{"name": "admin"}]   
        mock_get_count_admin_role.return_value = {"admin": 5}
        mock_delete_user.return_value = {"id": 23, "name": "Ankit Saxena", "age": 34, "email": "something@gmail.com", "active": False}

        user_id = 23
        current_user = {"user_id": 27, "roles": {"admin"}, "permissions": {"delete_users"}}
        connection = None

        row = user_service.delete_user(user_id, current_user, connection)

        assert row["id"] == 23
        assert row["name"] == "Ankit Saxena"
        assert row["age"] == 34
        assert row["email"] == "something@gmail.com"
        assert row["active"] == False
        mock_delete_user.assert_called_once_with(23, None)
        mock_get_user.assert_called_once_with(23, None)
        mock_get_user_role.assert_called_once_with(23, None)
        mock_get_count_admin_role.assert_called_once_with(None)

def test_delete_active_non_admin_user():

    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.get_user_role") as mock_get_user_role,
        patch("app.user_service.user_repository.delete_user") as mock_delete_user
    ):
        mock_get_user.return_value = {"id": 27, "name": "Harsh Saxena", "age": 36, "email": "harsh30122@gmail.com" , "active": True}
        mock_get_user_role.return_value = [{"name": "user"}]

        user_id = 27
        connection = None
        current_user = {"user_id": 27,"roles": ["admin"],"permissions": ["delete_users"]}

        with pytest.raises(ActiveUserDeletionError):
            user_service.delete_user(user_id, current_user, connection)

        mock_delete_user.assert_not_called()

def test_delete_last_admin_user():

    user_id = 27
    connection = None
    current_user = {"user_id": 27,"roles": ["admin"],"permissions": ["delete_users"]}

    with(
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.get_user_role") as mock_get_user_role,
        patch("app.user_service.user_repository.get_count_admin_role") as mock_get_count_admin_role,
        patch("app.user_service.user_repository.delete_user") as mock_delete_user
    ):
        mock_get_user.return_value = {"id": 27, "name": "Harsh Saxena", "age": 36, "email": "harsh30122@gmail.com" , "active": False}
        mock_get_user_role.return_value = [{"name": "admin"}]
        mock_get_count_admin_role.return_value = {"admin": 1}

        with pytest.raises(LastAdminRoleDeletionError):
            user_service.delete_user(user_id, current_user, connection)

        mock_delete_user.assert_not_called() 

@pytest.fixture
def admin_user():
    return {"user_id": 27, "roles": {"admin"}, 
            "permissions": {"update_own_profile","view_own_profile","view_all_users_profile","delete_users","update_user_info","deactivate_users","modify_user_roles"}}

@pytest.fixture
def support_agent_user():
    return {"user_id": 25, "roles": {"support_agent"}, "permissions": {"view_all_users_profile","update_user_info","update_own_profile","view_own_profile"}}
    
@pytest.fixture
def regular_user():
    return {"user_id": 29, "roles": {"user"}, "permissions": {"update_own_profile","view_own_profile"}}

@pytest.fixture
def get_existing_user():
    return {"id": 29, "name": "Ankit Saxena", "age": 34, "email": "ankit@gmail.com", "active": False}

def test_delete_non_existent_user(admin_user):

    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.get_user_role") as mock_get_user_role,
        patch("app.user_service.user_repository.delete_user") as mock_delete_user
    ):
        mock_get_user.return_value = None

        user_id = 999
        connection = None

        with pytest.raises(UserNotFoundError):
            user_service.delete_user(user_id, admin_user, connection)

        mock_get_user_role.assert_not_called()
        mock_delete_user.assert_not_called()

def test_delete_inactive_admin_with_multiple_admin(admin_user, get_existing_user):

    with (
            patch("app.user_service.user_repository.get_user") as mock_get_user,
            patch("app.user_service.user_repository.get_user_role") as mock_get_user_role,
            patch("app.user_service.user_repository.get_count_admin_role") as mock_get_count_admin_role,
            patch("app.user_service.user_repository.delete_user") as mock_delete_user
        ):
            mock_get_user.return_value = get_existing_user
            mock_get_user_role.return_value = [{"name": "admin"}]
            mock_get_count_admin_role.return_value = {"admin": 5}
            mock_delete_user.return_value = {"id": 29, "name": "Ankit Saxena", "age": 34, "email": "ankit@gmail.com", "active": False}
    
            user_id = get_existing_user["id"]
            connection = None
    
            row = user_service.delete_user(user_id, admin_user, connection)

            mock_get_user.assert_called_once_with(29, None)
            mock_get_user_role.assert_called_once_with(29, None)
            mock_get_count_admin_role.assert_called_once_with(None)
            mock_delete_user.assert_called_once_with(29, None)
            assert row["name"] == "Ankit Saxena"
            assert row["active"] is False

def test_delete_without_permission(get_existing_user, regular_user):

    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.get_user_role") as mock_get_user_role,
        patch("app.user_service.user_repository.get_count_admin_role") as mock_get_count_admin_role,            
        patch("app.user_service.user_repository.delete_user") as mock_delete_user
    ):
        mock_get_user.return_value = get_existing_user

        user_id = get_existing_user["id"]
        connection = None

        with pytest.raises(UserPermissionDeniedError):
            user_service.delete_user(user_id, regular_user, connection)

        mock_get_user_role.assert_not_called()
        mock_get_count_admin_role.assert_not_called()
        mock_delete_user.assert_not_called()
        mock_get_user.assert_called_once_with(29, None)

def test_get_own_profile(get_existing_user, regular_user):

    with patch("app.user_service.user_repository.get_user") as mock_get_user:
        mock_get_user.return_value = get_existing_user

        user_id = get_existing_user["id"]
        connection = None

        row = user_service.get_user(user_id, regular_user, connection)

        assert row["id"] == 29
        assert row["name"] == "Ankit Saxena"
        assert row["age"] == 34
        assert row["email"] == "ankit@gmail.com"

def test_update_another_user_profile(get_existing_user, support_agent_user):

    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.update_user") as mock_update_user
    ):
        mock_get_user.return_value = get_existing_user
        mock_update_user.return_value = {"id": 29, "name": "Ankit Saxena G", "age": 35, "email": "ankit@gmail.com", "active": False}

        user_id = get_existing_user["id"]
        connection = None
        existing_user = ExistingUser(name="Ankit Saxena G", age=35)

        row = user_service.update_user(existing_user, user_id, support_agent_user, connection)

        assert row["name"] == "Ankit Saxena G"
        assert row["age"] == 35
        assert row["id"] == 29
        mock_get_user.assert_called_once_with(29, None)
        mock_update_user.assert_called_once_with(existing_user, user_id, connection)

def test_user_creation():

    with (
        patch("app.user_service.user_repository.post_user") as mock_post_user,
        patch("app.user_service.user_repository.create_user_role") as mock_create_user_role
    ):
        mock_post_user.return_value = {"id": 38, "name": "Honey Saxena", "age": 32, "email": "honey@gmail.com", "active": True}
        mock_create_user_role.return_value = {"user_id": 38, "role_id": 1}
        
        new_user = NewUser(
            name="Honey Saxena", 
            age=32, 
            email="honey@gmail.com", 
            password="imhoney"
        )
        connection = None

        row = user_service.post_user(new_user, connection)

        actual_user = mock_post_user.call_args.args[0]
        assert actual_user.name == "Honey Saxena"
        assert actual_user.password_hash != "imhoney"
        mock_post_user.assert_called_once()
        mock_create_user_role.assert_called_once_with(38, 1, None)

        assert row["role"] == "user"
        assert row["email"] == "honey@gmail.com"
        assert row["active"] is True
        assert row["id"] == 38

def test_user_creation_with_duplicate_email():

    with (
            patch("app.user_service.user_repository.post_user") as mock_post_user,
            patch("app.user_service.user_repository.create_user_role") as mock_create_user_role
    ):
        mock_post_user.side_effect = psycopg.errors.UniqueViolation

        new_user = NewUser(name="Honey", age=34, email="honey@gmail.com", password="imhoney")
        connection = None

        with pytest.raises(UserEmailAlreadyExistsError):
            user_service.post_user(new_user, connection)

        actual_user = mock_post_user.call_args.args[0]
        assert actual_user.name == "Honey"
        assert actual_user.password_hash != "imhoney"
        mock_post_user.assert_called_once()
        mock_create_user_role.assert_not_called()

def test_authenticate_user_login():

    user = UserLogin(email="something@gmail.com", password="jhdsjfsdfjsfjhdjshfjd")

    with (
        patch("app.user_service.user_repository.get_user_login") as mock_get_user_login,
        patch("app.user_service.user_repository.create_session") as mock_create_session
    ):
        mock_get_user_login.return_value = {"id": 29, "password_hash": user_service.password_hash.hash(user.password)}
        mock_create_session.return_value = {"id": 36, "user_id": 29, "session_id": user_service.secrets.token_urlsafe(32), "created_on": "2026-12-13", "expiry_on": "2027-01-13", "deactivated_on": ""}

        connection = None

        row = user_service.authenticate_user_login(user, connection)

        assert row["user_id"] == 29
        assert row["id"] == 36
        assert row["created_on"] == "2026-12-13"
        assert row["expiry_on"] == "2027-01-13"
        assert isinstance(row["session_id"], str)
        assert isinstance(mock_create_session.call_args.args[1], str)
        mock_get_user_login.assert_called_once_with("something@gmail.com", None)

def test_invalid_login_email():

    with (
        patch("app.user_service.user_repository.get_user_login") as mock_get_user_login
    ):
        mock_get_user_login.return_value = None

        invalid_user = UserLogin(email="invalid@gmail.com", 
                                 password="somethingsomething")
        connection = None

        with pytest.raises(InvalidEmailPasswordError):
            user_service.authenticate_user_login(invalid_user, connection)

        mock_get_user_login.assert_called_once_with("invalid@gmail.com", None)


def test_invalid_login_password():

    invalid_user = UserLogin(email="something@gmail.com", password="somethingsomething")

    incorrect_password = "somethingomething"
    
    hashed_password = user_service.password_hash.hash(incorrect_password)
    with (
            patch("app.user_service.user_repository.get_user_login") as mock_get_user_login,
            patch("app.user_service.user_repository.create_session") as mock_create_session
        ):

        mock_get_user_login.return_value = {"id": 29, "password_hash": hashed_password}

        connection = None

        with pytest.raises(InvalidEmailPasswordError):
            user_service.authenticate_user_login(invalid_user, connection)
        mock_create_session.assert_not_called()        

def test_valid_active_session(get_existing_user):

    with (
        patch("app.user_service.user_repository.get_active_session") as mock_get_active_session,
        patch("app.user_service.user_repository.get_user") as mock_get_user
    ):
        mock_get_active_session.return_value = {"user_id": 29}
        mock_get_user.return_value = get_existing_user

        session_id = "somestring"
        connection = None

        row = user_service.check_active_session(session_id, connection)

        assert row["name"] == "Ankit Saxena"
        assert row["id"] == 29
        assert row["age"] == 34
        assert row["email"] == "ankit@gmail.com"
        assert row["active"] is False
        mock_get_active_session.assert_called_once_with("somestring", None)
        mock_get_user.assert_called_once_with(29, None)

def test_invalid_session():

    with (
            patch("app.user_service.user_repository.get_active_session") as mock_get_active_session,
            patch("app.user_service.user_repository.get_user") as mock_get_user
        ):

        mock_get_active_session.return_value = None

        session_id = "somestring"
        connection = None

        with pytest.raises(InvalidSessionError):
            user_service.check_active_session(session_id, connection)

        mock_get_user.assert_not_called()
        mock_get_active_session.assert_called_once_with("somestring", None)

def test_valid_add_user_role(admin_user, get_existing_user):

    user = UserRole(id=29, role="support_agent", operation="add")

    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.get_role_id") as mock_get_role_id,
        patch("app.user_service.user_repository.create_user_role") as mock_create_user_role
    ):
        mock_get_user.return_value = get_existing_user
        mock_get_role_id.return_value = {"role_id": 2}
        mock_create_user_role.return_value = {"user_id": 29, "role_id": 2}

        connection = None
        row = user_service.modify_user_role(user, admin_user, connection)

        assert row["message"] == "User role added"
        mock_get_user.assert_called_once_with(29, None)
        mock_get_role_id.assert_called_once_with("support_agent", None)
        mock_create_user_role.assert_called_once_with(29, 2, None)

def test_user_role_to_add_already_exists(admin_user, get_existing_user):

    user = UserRole(id=29, role="user", operation="add")
    
    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.get_role_id") as mock_get_role_id,
        patch("app.user_service.user_repository.create_user_role") as mock_create_user_role
    ):
        mock_get_user.return_value = get_existing_user
        mock_get_role_id.return_value = {"role_id": 1}
        mock_create_user_role.side_effect = psycopg.errors.UniqueViolation

        connection = None
        with pytest.raises(UserRoleAlreadyExistsError):
            user_service.modify_user_role(user, admin_user, connection)

        mock_get_user.assert_called_once_with(29, None)
        mock_get_role_id.assert_called_once_with("user", None)
        mock_create_user_role.assert_called_once_with(29, 1, None)

def test_reactivate_user(admin_user, get_existing_user):

    with (
        patch("app.user_service.user_repository.get_user") as mock_get_user,
        patch("app.user_service.user_repository.update_user_status") as mock_update_user_status
    ):
        mock_get_user.return_value = get_existing_user
        mock_update_user_status.return_value = {"id": 29, "name": "Ankit Saxena", "age": 34, "email": "ankit@gmail.com", "active": True}

        user = UserStatus(id=29, status="reactivate")
        connection = None

        row = user_service.modify_user_status(user, admin_user, connection)
        assert row["active"] is True
        assert row["id"] == 29
        assert row["name"] == "Ankit Saxena"
        mock_get_user.assert_called_once_with(29, None)
        mock_update_user_status.assert_called_once_with(29, True, None)  

def test_get_users(support_agent_user):
    with (
        patch("app.user_repository.get_users") as mock_get_users
    ):
        mock_get_users.return_value = [
            {"user_id": 27, "name": "harsh", "age": 36, "email": "harsh30122@gmail.com", "active": True, "role": "user"},
            {"user_id": 27, "name": "harsh", "age": 36, "email": "harsh30122@gmail.com", "active": True, "role": "admin"},
            {"user_id": 30, "name": "dudu", "age": 36, "email": "dudu@gmail.com", "active": True, "role": "support_agent"}
        ]

        rows = user_service.get_users(support_agent_user, None, True)

        user_27 = [user for user in rows if user["id"] == 27]
        assert user_27[0]["roles"] == ["user", "admin"]
        assert user_27[0]["id"] == 27
        assert len(user_27) == 1