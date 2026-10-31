from pydantic import BaseModel

class NewUser(BaseModel):
    name: str
    age: int

class ExistingUser(BaseModel):
    name: str
    age: int
    active: bool

class UserResponse(BaseModel):
    id: int
    name: str
    age: int
    active: bool

class ErrorDetail(BaseModel):
    code: str
    message: str 

class ErrorResponse(BaseModel):
    error: ErrorDetail