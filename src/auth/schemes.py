from pydantic import BaseModel,EmailStr
from sqlmodel import Field
from typing import List
from src.db.models import Book
from src.reviews.schemes import ReviewModel
import uuid
from datetime import datetime

class UserLogin(BaseModel):
    email: str = Field(max_length=40)
    password: str  = Field(min_length=8)

class UserModel(BaseModel):
    uid: uuid.UUID
    user_name: str = Field(min_length=3, max_length=20)
    first_name: str | None
    last_name: str | None
    email: EmailStr
    is_verified: bool = False 

class BookModel(UserModel):
    books: List[Book] 
    reviews: List[ReviewModel]  
        
class UserCreate(BaseModel):
    user_name: str = Field(max_length=8)
    first_name: str | None = Field(default=None, max_length=50)
    last_name: str | None = Field(default=None, max_length=50)
    email: EmailStr
    password: str  = Field(min_length=8)

class EmailModel(BaseModel):
    addresses:List[str]   

class PasswordResetRequestModel(BaseModel):
    email: str


class PasswordResetConfirmModel(BaseModel):
    new_password: str
    confirm_new_password: str         