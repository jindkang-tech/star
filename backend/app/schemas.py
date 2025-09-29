"""Pydantic schemas that define the API contract.

Separate Create/Base vs Read models so we control what fields are writable and
what fields are returned from the API.
"""

from pydantic import BaseModel
from typing import List, Optional

class AuthorBase(BaseModel):
    name: str

class AuthorCreate(AuthorBase):
    pass

class Author(AuthorBase):
    id: int
    class Config:
        from_attributes = True

class BookBase(BaseModel):
    title: str
    author_id: int

class BookCreate(BookBase):
    pass

class Book(BookBase):
    id: int
    class Config:
        from_attributes = True

class ReaderBase(BaseModel):
    name: str

class ReaderCreate(ReaderBase):
    pass

class Reader(ReaderBase):
    id: int
    class Config:
        from_attributes = True

class BookWithAuthor(BaseModel):
    id: int
    title: str
    author_name: str

class PopularAuthor(BaseModel):
    author_id: int
    author_name: str
    total_readers: int

class UserStats(BaseModel):
    total_books_read: int
    top_authors: List[PopularAuthor]
