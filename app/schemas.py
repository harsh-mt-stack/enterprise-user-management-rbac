from pydantic import BaseModel, Field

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

class ErrorDetail(BaseModel):
    code: str
    message: str 

class ErrorResponse(BaseModel):
    error: ErrorDetail