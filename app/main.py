from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from .users import router
from .exceptions import (UserNotFoundError, UserActiveError, UserEmailAlreadyExistsError, 
    InvalidEmailPasswordError, InvalidSessionError, UserPermissionDeniedError)

app = FastAPI()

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

@app.exception_handler(UserActiveError)
def delete_active_user_error(request: Request, exc: UserActiveError):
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

app.include_router(router=router)

