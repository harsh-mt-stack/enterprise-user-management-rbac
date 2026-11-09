from pydantic import BaseModel, Field
from datetime import datetime

class NewUser(BaseModel):
    name: str = Field(min_length=2, max_length=50, pattern=r"^([a-zA-Z]+|[a-zA-Z]+ [a-zA-Z]+)$")
    age: int = Field(gt=0)
    email: str
    password: str

class UserToCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50, pattern=r"^([a-zA-Z]+|[a-zA-Z]+ [a-zA-Z]+)$")
    age: int = Field(gt=0)
    email: str
    password_hash: str

class ExistingUser(BaseModel):
    name: str = Field(min_length=2, max_length=50, pattern=r"^([a-zA-Z]+|[a-zA-Z]+ [a-zA-Z]+)$")
    age: int = Field(gt=0)
    active: bool

class UserResponse(BaseModel):
    id: int
    name: str 
    age: int
    email: str
    active: bool

class UserLogin(BaseModel):
    email: str
    password: str

class UserLogout(BaseModel):
    message: str

class UserSessionResponse(BaseModel):
    id: int
    user_id: int
    created_on: datetime
    expiry_on: datetime

class ErrorDetail(BaseModel):
    code: str
    message: str 

class ErrorResponse(BaseModel):
    error: ErrorDetail

