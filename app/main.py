from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from .users import router
from .exceptions import (UserNotFoundError, ActiveUserDeletionError, UserEmailAlreadyExistsError, 
    InvalidEmailPasswordError, InvalidSessionError, UserPermissionDeniedError, UserRoleAlreadyExistsError,
    UserRoleDoesNotExistError, LastAdminRoleDeletionError, LastUserRoleDeletionError)
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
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

@app.exception_handler(UserNotFoundError)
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

@app.exception_handler(ActiveUserDeletionError)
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

@app.exception_handler(UserEmailAlreadyExistsError)
def user_email_already_exist_error(request: Request, exc: UserEmailAlreadyExistsError):
    return JSONResponse(
        status_code=409,
        content={
            "error":{
                "code": "EMAIL_ALREADY_EXISTS",
                "message": "Email already exists"
            }
        }
    )

@app.exception_handler(InvalidEmailPasswordError)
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

@app.exception_handler(InvalidSessionError)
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

@app.exception_handler(UserPermissionDeniedError)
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

@app.exception_handler(UserRoleAlreadyExistsError)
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

@app.exception_handler(UserRoleDoesNotExistError)
def user_role_already_exists_error(request: Request, exc: UserRoleDoesNotExistError):
    return JSONResponse(
        status_code=404,
        content={
            "error":{
                "code": "USER_ROLE_DOES_NOT_EXIST",
                "message": "Requested user role to be deleted does not exist for the user"
            }
        }
    )

@app.exception_handler(LastAdminRoleDeletionError)
def user_role_already_exists_error(request: Request, exc: LastAdminRoleDeletionError):
    return JSONResponse(
        status_code=422,
        content={
            "error":{
                "code": "LAST_ADMIN_ROLE_DELETION",
                "message": "Last admin user remaining cannot be deleted"
            }
        }
    )

@app.exception_handler(LastUserRoleDeletionError)
def user_role_already_exists_error(request: Request, exc: LastUserRoleDeletionError):
    return JSONResponse(
        status_code=422,
        content={
            "error":{
                "code": "LAST_USER_ROLE_DELETION",
                "message": "Last remaining user role cannot be deleted"
            }
        }
    )

app.include_router(router=router)

