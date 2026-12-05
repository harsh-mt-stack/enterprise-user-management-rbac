from .exceptions import (UserNotFoundError, ActiveUserDeletionError, UserEmailAlreadyExistsError, 
    InvalidEmailPasswordError, InvalidSessionError, UserPermissionDeniedError, UserRoleAlreadyExistsError,
    UserRoleDoesNotExistError, LastAdminRoleDeletionError, LastUserRoleDeletionError, LastAdminDeactivationError)
from fastapi.responses import JSONResponse
from fastapi import FastAPI, Request

def register_exception_handlers(app: FastAPI):
    app.add_exception_handler(Exception, general_exception_handler)
    app.add_exception_handler(UserNotFoundError, user_not_found_error)
    app.add_exception_handler(ActiveUserDeletionError, delete_active_user_error)
    app.add_exception_handler(UserEmailAlreadyExistsError, user_email_already_exists_error)
    app.add_exception_handler(InvalidEmailPasswordError, invalid_email_password_error)
    app.add_exception_handler(InvalidSessionError, invalid_session_error)
    app.add_exception_handler(UserPermissionDeniedError, user_permission_denied_error)
    app.add_exception_handler(UserRoleAlreadyExistsError, user_role_already_exists_error)
    app.add_exception_handler(UserRoleDoesNotExistError, user_role_does_not_exist_error)
    app.add_exception_handler(LastAdminRoleDeletionError, last_admin_role_deletion_error)
    app.add_exception_handler(LastUserRoleDeletionError, last_user_role_deletion_error)
    app.add_exception_handler(LastAdminDeactivationError, last_admin_deactivation_error)


def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "Internal Server Error"
            }
        }
    )

def user_not_found_error(request: Request, exc: UserNotFoundError):
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "USER_NOT_FOUND",
                "message": "User not found"
            }
        }
    )

def delete_active_user_error(request: Request, exc: ActiveUserDeletionError):
    return JSONResponse(
        status_code=422,
        content={
            "error":{
                "code": "ACTIVE_USER_DELETION",
                "message": "Active user cannot be deleted"
            }
        }
    )

def user_email_already_exists_error(request: Request, exc: UserEmailAlreadyExistsError):
    return JSONResponse(
        status_code=409,
        content={
            "error":{
                "code": "EMAIL_ALREADY_EXISTS",
                "message": "Email already exists"
            }
        }
    )

def invalid_email_password_error(request: Request, exc: InvalidEmailPasswordError):
    return JSONResponse(
        status_code=401,
        content={
            "error":{
                "code": "INVALID_EMAIL_OR_PASSWORD",
                "message": "Email or Password is invalid"
            }
        }
    )

def invalid_session_error(request: Request, exc: InvalidSessionError):
    return JSONResponse(
        status_code=401,
        content={
            "error":{
                "code": "INVALID_SESSION_ERROR",
                "message": "Invalid Session"
            }
        }
    )

def user_permission_denied_error(request: Request, exc: UserPermissionDeniedError):
    return JSONResponse(
        status_code=403,
        content={
            "error":{
                "code": "USER_PERMISSION_DENIED",
                "message": "You do not have permission to access this resource."
            }
        }
    )

def user_role_already_exists_error(request: Request, exc: UserRoleAlreadyExistsError):
    return JSONResponse(
        status_code=409,
        content={
            "error":{
                "code": "USER_ROLE_ALREADY_EXISTS",
                "message": "Requested user role already exists for the user"
            }
        }
    )

def user_role_does_not_exist_error(request: Request, exc: UserRoleDoesNotExistError):
    return JSONResponse(
        status_code=404,
        content={
            "error":{
                "code": "USER_ROLE_DOES_NOT_EXIST",
                "message": "Requested user role to be deleted does not exist for the user"
            }
        }
    )

def last_admin_role_deletion_error(request: Request, exc: LastAdminRoleDeletionError):
    return JSONResponse(
        status_code=422,
        content={
            "error":{
                "code": "LAST_ADMIN_ROLE_DELETION",
                "message": "Last admin user remaining cannot be deleted"
            }
        }
    )

def last_user_role_deletion_error(request: Request, exc: LastUserRoleDeletionError):
    return JSONResponse(
        status_code=422,
        content={
            "error":{
                "code": "LAST_USER_ROLE_DELETION",
                "message": "Last remaining user role cannot be deleted"
            }
        }
    )

def last_admin_deactivation_error(request: Request, exc: LastAdminDeactivationError):
    return JSONResponse(
        status_code=422,
        content={
            "error":{
                "code": "LAST_ADMIN_DEACTIVATION_ERROR",
                "message": "Last remaining admin cannot be deactivated"
            }
        }
    )
