from pydantic import BaseModel
import uuid
from datetime import datetime 
from typing import List
from src.reviews.schemes import ReviewModel

class createModel(BaseModel):
    title:str
    author:str
    year:int
class updateModel(BaseModel):
    title:str
    author:str
    year:int  


class BookSchema(BaseModel):
    uid: uuid.UUID 
    title: str
    author: str
    year: int
    created_at: datetime
    updated_at: datetime  

class BookReviewSchema(BookSchema):
      reviews: List[ReviewModel]      