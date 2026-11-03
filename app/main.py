from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from .users import router
from .exceptions import UserNotFoundError, UserActiveError, UserEmailAlreadyExistsError

app = FastAPI()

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

app.include_router(router=router)

