from typing import List, Optional
from sqlmodel import SQLModel, Field, Column, Relationship
import uuid
from datetime import datetime
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import func

class Book(SQLModel, table=True):
    __tablename__ = "Books"
    
    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            primary_key=True,
            unique=True,
            nullable=False,
            default=uuid.uuid4  # ← Generates UUID in Python
        )
    )
    title: str
    author: str
    year: int
    user_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="Users.uid")
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, server_default=func.now()))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, server_default=func.now()))
    user: Optional["User"] = Relationship(back_populates="books")
    reviews: list["Reviews"] = Relationship(back_populates="book", sa_relationship_kwargs={"lazy": "selectin"})
    tags: List["Tag"] = Relationship(
        link_model="BookTag",
        back_populates="books",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    def __repr__(self) -> str:
        return f"<Book {self.title}>"
    


class User(SQLModel,table=True):
    __tablename__ ="Users"
    uid: uuid.UUID = Field(sa_column=Column(pg.UUID, primary_key=True, default=uuid.uuid4, nullable=False,unique=True))
    user_name: str = Field(nullable=False)
    email: str
    first_name: str = Field(nullable=False)
    last_name: str = Field(nullable=False)
    password_hash: str
    role: str = Field(sa_column=Column(pg.VARCHAR, server_default="user"))
    is_verified: bool = Field(default=False)
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, server_default=func.now()))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, server_default=func.now()))
    books: list["Book"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "selectin"})
    reviews: list["Reviews"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "selectin"})
    def __repr__(self):
        return f"User(uid={self.uid}, user_name={self.user_name}, email={self.email})"
    

class Reviews(SQLModel, table=True):
    __tablename__ = "reviews"

    uid: uuid.UUID = Field(sa_column=Column(pg.UUID, primary_key=True, unique=True, nullable=False, default=uuid.uuid4))
    rating: int = Field(ge=1, le=5)
    review_text: str
    user_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="Users.uid")
    book_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="Books.uid")
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, server_default=func.now()))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, server_default=func.now()))
    user: Optional["User"] = Relationship(back_populates="reviews")
    book: Optional["Book"] = Relationship(back_populates="reviews")

    def __repr__(self) -> str:
        return f"<Review {self.rating} by User {self.user_uid} for Book {self.book_uid}>"
    

... # the rest of the file

class BookTag(SQLModel, table=True):
    book_id: uuid.UUID = Field(default=None, foreign_key="Books.uid", primary_key=True)
    tag_id: uuid.UUID = Field(default=None, foreign_key="tags.uid", primary_key=True)


class Tag(SQLModel, table=True):
    __tablename__ = "tags"
    uid: uuid.UUID = Field(
        sa_column=Column(pg.UUID, nullable=False, primary_key=True, default=uuid.uuid4)
    )
    name: str = Field(sa_column=Column(pg.VARCHAR, nullable=False))
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    books: List["Book"] = Relationship(
        link_model=BookTag,
        back_populates="tags",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    def __repr__(self) -> str:
        return f"<Tag {self.name}>"

