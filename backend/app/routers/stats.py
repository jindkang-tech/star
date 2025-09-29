"""Aggregated statistics endpoints.

This router exposes read-only analytics such as most popular books and
authors, and per-user stats (using the first reader as the demo user).
"""

from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy import func, distinct
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .. import models, schemas

router = APIRouter()


def get_db():
    """Dependency that yields a DB session and closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/popular-books", response_model=List[schemas.BookWithAuthor])
def popular_books(limit: int = 10, db: Session = Depends(get_db)):
    """Return top books by number of distinct readers."""
    q = (
        db.query(
            models.Book.id,
            models.Book.title,
            models.Author.name.label("author_name"),
            func.count(distinct(models.book_readers.c.reader_id)).label("num_readers"),
        )
        .join(models.Author, models.Book.author_id == models.Author.id)
        .outerjoin(models.book_readers, models.book_readers.c.book_id == models.Book.id)
        .group_by(models.Book.id, models.Author.name)
        .order_by(func.count(distinct(models.book_readers.c.reader_id)).desc(), models.Book.title.asc())
        .limit(limit)
    )
    rows = q.all()
    return [schemas.BookWithAuthor(id=r.id, title=r.title, author_name=r.author_name) for r in rows]

@router.get("/most-popular-author", response_model=schemas.PopularAuthor)
def most_popular_author(db: Session = Depends(get_db)):
    """Return the author with the highest number of distinct readers."""
    q = (
        db.query(
            models.Author.id.label("author_id"),
            models.Author.name.label("author_name"),
            func.count(distinct(models.book_readers.c.reader_id)).label("total_readers"),
        )
        .join(models.Book, models.Book.author_id == models.Author.id)
        .outerjoin(models.book_readers, models.book_readers.c.book_id == models.Book.id)
        .group_by(models.Author.id, models.Author.name)
        .order_by(func.count(distinct(models.book_readers.c.reader_id)).desc())
        .limit(1)
    )
    row = q.first()
    return schemas.PopularAuthor(author_id=row.author_id, author_name=row.author_name, total_readers=row.total_readers) if row else schemas.PopularAuthor(author_id=0, author_name="", total_readers=0)

@router.get("/user-stats", response_model=schemas.UserStats)
def user_stats(db: Session = Depends(get_db)):
    """Return stats for the first reader as a demo user."""
    user = db.query(models.Reader).order_by(models.Reader.id.asc()).first()
    if not user:
        return schemas.UserStats(total_books_read=0, top_authors=[])

    total_books = (
        db.query(func.count(models.book_readers.c.book_id))
        .filter(models.book_readers.c.reader_id == user.id)
        .scalar()
    ) or 0

    top_authors_q = (
        db.query(
            models.Author.id.label("author_id"),
            models.Author.name.label("author_name"),
            func.count(models.Book.id).label("books_read"),
        )
        .join(models.Book, models.Book.author_id == models.Author.id)
        .join(models.book_readers, models.book_readers.c.book_id == models.Book.id)
        .filter(models.book_readers.c.reader_id == user.id)
        .group_by(models.Author.id, models.Author.name)
        .order_by(func.count(models.Book.id).desc(), models.Author.name.asc())
        .limit(3)
    ).all()

    top_authors = [
        schemas.PopularAuthor(author_id=r.author_id, author_name=r.author_name, total_readers=r.books_read)
        for r in top_authors_q
    ]

    return schemas.UserStats(total_books_read=total_books, top_authors=top_authors)
