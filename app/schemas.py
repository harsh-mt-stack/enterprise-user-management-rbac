from pydantic import BaseModel, Field, EmailStr
from datetime import datetime

class NewUser(BaseModel):
    name: str = Field(min_length=2, max_length=50, pattern=r"^[\p{L}]+(?:[ '-][\p{L}]+)*$")
    age: int = Field(gt=0)
    email: EmailStr
    password: str

class UserToCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50, pattern=r"^[\p{L}]+(?:[ '-][\p{L}]+)*$")
    age: int = Field(gt=0)
    email: EmailStr
    password_hash: str

class ExistingUser(BaseModel):
    name: str = Field(min_length=2, max_length=50, pattern=r"^[\p{L}]+(?:[ '-][\p{L}]+)*$")
    age: int = Field(gt=0)

class UserResponse(BaseModel):
    id: int
    name: str 
    age: int
    email: str
    active: bool

class ActiveUsersInfo(BaseModel):
    id: int
    name: str
    age: int
    email: str
    active: bool
    roles: list[str]

class AuthUser(UserResponse):
    roles: list[str]
    permissions: list[str]

class UserRoleInfo(BaseModel):
    id: int
    roles: list[str]

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserStatus(BaseModel):
    id: int
    status: str= Field(pattern=r"^(reactivate|deactivate)$")

class UserLogout(BaseModel):
    message: str

class UserSessionResponse(BaseModel):
    id: int
    user_id: int
    created_on: datetime
    expiry_on: datetime

class UserRole(BaseModel):
    id: int
    role: str = Field(pattern=r"^(admin|support_agent|user)$")
    operation: str = Field(pattern=r"^(add|delete)$")

class ErrorDetail(BaseModel):
    code: str
    message: str 

class ErrorResponse(BaseModel):
    error: ErrorDetail

