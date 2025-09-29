"""ORM models for Authors, Books, Readers and the many-to-many association.

Relationships:
- Author 1..* Book
- Reader *..* Book via association table `book_readers`
"""

from sqlalchemy import Column, Integer, String, ForeignKey, Table, UniqueConstraint
from sqlalchemy.orm import relationship, Mapped, mapped_column
from .database import Base

book_readers = Table(
    "book_readers",
    Base.metadata,
    Column("book_id", ForeignKey("books.id"), primary_key=True),
    Column("reader_id", ForeignKey("readers.id"), primary_key=True),
    UniqueConstraint("book_id", "reader_id", name="uq_book_reader")
)

class Author(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, index=True)

    # Backref to authored books; delete author => delete their books
    books: Mapped[list["Book"]] = relationship("Book", back_populates="author", cascade="all, delete-orphan")

class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String, index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="CASCADE"))

    author: Mapped[Author] = relationship("Author", back_populates="books")
    # Many-to-many: which readers have read this book
    readers: Mapped[list["Reader"]] = relationship(
        "Reader",
        secondary=book_readers,
        back_populates="books"
    )

class Reader(Base):
    __tablename__ = "readers"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, index=True)

    # Many-to-many: which books this reader has read
    books: Mapped[list[Book]] = relationship(
        "Book",
        secondary=book_readers,
        back_populates="readers"
    )
