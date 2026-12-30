from sqlalchemy import create_engine, String, Integer, ForeignKey, Table, Column, Date
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session
from datetime import date
from pathlib import Path

DB_PATH = Path(__file__).with_name("library.db")
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

class Base(DeclarativeBase):
    pass

# Association table for Book <-> Author (many-to-many)
book_authors = Table(
    "book_authors",
    Base.metadata,
    Column("book_id", Integer, ForeignKey("books.id"), primary_key=True),
    Column("author_id", Integer, ForeignKey("authors.id"), primary_key=True),
)

class Author(Base):
    """A person who has writeen one or more books."""
    __tablename__ = "authors"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    bio: Mapped[str | None] = mapped_column(String(500))
    
    books: Mapped[list["Book"]] = relationship(
        secondary=book_authors, back_populates="authors"
    )
    
class Member(Base):
    """A library member who can borrow books."""
    __tablename__ = "members"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    membership_date: Mapped[date] = mapped_column(Date, default=date.today)
    
    borrowings: Mapped[list["Borrowing"]] = relationship(
        back_populates="member", cascade="all, delete-orphan"
        )
    
class Book(Base):
    """A book in the library's collection."""
    __tablename__ = "books"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    isbn: Mapped[str] = mapped_column(String(20), unique=True)
    year_published: Mapped[int | None] = mapped_column(Integer)
    available_copies: Mapped[int] = mapped_column(Integer, default=1)
    
    authors: Mapped[list["Author"]] = relationship(
        secondary=book_authors, back_populates="books"
    )
    borrowings: Mapped[list["Borrowing"]] = relationship(
        back_populates="book", cascade="all, delete-orphan"
        )
    
class Borrowing(Base):
    """A list of borrowed books with dates."""
    __tablename__ = "borrowings"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(Integer, ForeignKey("books.id"))
    member_id: Mapped[int] = mapped_column(Integer, ForeignKey("members.id"))
    checkout_date: Mapped[date] = mapped_column(Date, default=date.today)
    return_date: Mapped[date | None] = mapped_column(Date)
    
    book: Mapped["Book"] = relationship(back_populates="borrowings")
    member: Mapped["Member"] = relationship(back_populates="borrowings")
    
def init_db():
    """Create all tables in the database. Call once before using any other functions."""
    Base.metadata.create_all(engine)
    
if __name__ == "__main__":
    init_db()
    with Session(engine) as session:
        session.query(Book).all()
    print("Models OK")