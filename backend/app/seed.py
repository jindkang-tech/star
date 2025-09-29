"""Database seeding to populate demo authors, books and reading relations."""

from sqlalchemy.orm import Session
from . import models


def seed_database(db: Session) -> None:
    """Populate the database with demo data if it's empty.

    The function is idempotent: if at least one author exists, it does nothing.
    """
    if db.query(models.Author).first():
        return

    author_names = [
        "Ursula K. Le Guin",
        "Isaac Asimov",
        "Octavia E. Butler",
        "Terry Pratchett",
    ]
    authors = [models.Author(name=n) for n in author_names]
    db.add_all(authors)
    db.flush()

    books_data = [
        ("A Wizard of Earthsea", authors[0]),
        ("The Tombs of Atuan", authors[0]),
        ("The Farthest Shore", authors[0]),
        ("Foundation", authors[1]),
        ("Foundation and Empire", authors[1]),
        ("Second Foundation", authors[1]),
        ("Kindred", authors[2]),
        ("Parable of the Sower", authors[2]),
        ("Parable of the Talents", authors[2]),
        ("Guards! Guards!", authors[3]),
        ("Mort", authors[3]),
        ("Small Gods", authors[3]),
        ("Equal Rites", authors[3]),
        ("Pyramids", authors[3]),
        ("Wyrd Sisters", authors[3]),
    ]

    books = [models.Book(title=title, author_id=author.id) for title, author in books_data]
    db.add_all(books)
    db.flush()

    readers = [models.Reader(name=n) for n in ["Alice", "Bob", "Charlie", "Dana", "Eve"]]
    db.add_all(readers)
    db.flush()

    def read(reader, titles):
        """Associate a set of book titles as read by the given reader."""
        for t in titles:
            book = next(b for b in books if b.title == t)
            reader.books.append(book)

    read(readers[0], [
        "A Wizard of Earthsea", "The Tombs of Atuan", "Foundation",
        "Kindred", "Guards! Guards!", "Mort", "Small Gods"
    ])
    read(readers[1], [
        "Foundation", "Foundation and Empire", "Second Foundation", "Mort",
        "Equal Rites", "Pyramids"
    ])
    read(readers[2], [
        "Kindred", "Parable of the Sower", "Parable of the Talents", "Mort",
        "Small Gods", "Wyrd Sisters"
    ])
    read(readers[3], [
        "Guards! Guards!", "Mort", "Small Gods", "Equal Rites"
    ])
    read(readers[4], [
        "Foundation", "Mort", "Small Gods"
    ])

    db.commit()
