from models import engine, Book, Author, Member, Borrowing
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload
from datetime import date, timedelta
from sqlalchemy.exc import IntegrityError


# ──────────────────────────────────────────
# CREATE
# ──────────────────────────────────────────

def add_book(title: str, isbn: str, year_published: int = None,
             available_copies: int = 1, author_ids: list[int] = None):
    """Add a new book to the database. Returns the created Book object."""
    with Session(engine, expire_on_commit=False) as session:
        authors = []
        for author_id in author_ids or []:
            author = session.get(Author, author_id)
            if author is None:
                raise ValueError(f"No author found with ID {author_id}")
            authors.append(author)
            
        book = Book(
            title=title,
            isbn=isbn,
            year_published=year_published,
            available_copies=available_copies,
            authors=authors,
        )
        session.add(book)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            raise ValueError(f"A book with ISBN {isbn} already exists")
        return book


def add_author(name: str, bio: str = None):
    """Add a new author. Returns the created Author object."""
    with Session(engine, expire_on_commit=False) as session:
        author = Author(name=name, bio=bio)
        session.add(author)
        session.commit()
        return author


def add_member(name: str, email: str):
    """
    Register a new member with today's date as membership_date.
    Returns the created Member object.
    """
    with Session(engine, expire_on_commit=False) as session:
        member = Member(name=name, email=email)
        session.add(member)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            raise ValueError(f"A member with email {email} already exists")
        return member


def checkout_book(book_id: int, member_id: int):
    """
    Check out a book to a member.
    Decrements available_copies by 1 and sets checkout_date to today.
    Raises ValueError if available_copies == 0.
    Returns the created Borrowing object.
    """
    with Session(engine, expire_on_commit=False) as session:
        book = session.get(Book, book_id)
        if book is None:
            raise ValueError(f"No book found with ID {book_id}")
        member = session.get(Member, member_id)
        if member is None:
            raise ValueError(f"No member found with ID {member_id}")
        if book.available_copies == 0:
            raise ValueError(f"No copies of {book.title} are available")
        book.available_copies -= 1 
        borrowing = Borrowing(book_id=book_id, member_id=member_id)
        session.add(borrowing)
        session.commit()
        return borrowing


# ──────────────────────────────────────────
# READ
# ──────────────────────────────────────────
def list_authors():
    """Return a list of all Author objects."""
    with Session(engine) as session:
        return session.scalars(select(Author)).all()

def list_books():
    """Return a list of all Book objects."""
    with Session(engine) as session:
        stmt = select(Book).options(selectinload(Book.authors))
        return session.scalars(stmt).all()


def search_books_by_title(title: str):
    """Return books whose title contains the given string (case-insensitive)."""
    with Session(engine) as session:
        stmt = ( 
        select(Book)
        .options(selectinload(Book.authors))
        .where(Book.title.ilike(f"%{title}%"))
        )
        return session.scalars(stmt).all()


def find_books_by_author(author_name: str):
    """Return all books associated with an author whose name contains author_name."""
    with Session(engine) as session:
        stmt = (
            select(Book)
            .options(selectinload(Book.authors))
            .where(Book.authors.any(Author.name.ilike(f"%{author_name}%")))
        )
        return session.scalars(stmt).all()


def list_member_borrowings(member_id: int):
    """Return all active (unreturned) Borrowing objects for the given member."""
    with Session(engine) as session:
        stmt = (
            select(Borrowing)
            .options(selectinload(Borrowing.book))
            .where(
                Borrowing.member_id == member_id,
                Borrowing.return_date.is_(None),
            )
        )
        return session.scalars(stmt).all()


def list_overdue_books(days: int = 14):
    """
    Return Borrowing objects where return_date is NULL and
    checkout_date is more than `days` days ago.
    """
    with Session(engine) as session:
        cutoff = date.today() - timedelta(days=days)
        stmt = (
            select(Borrowing)
            .options(selectinload(Borrowing.book), selectinload(Borrowing.member))
            .where(
                Borrowing.return_date.is_(None),
                Borrowing.checkout_date < cutoff,
            )
        )
        return session.scalars(stmt).all()
    
def most_popular_books(limit: int = 5):
    """Return (title, times borrowed) for the most borrowed books."""
    with Session(engine) as session:
        stmt = (
            select(Book.title, func.count(Borrowing.id))
            .join(Book.borrowings)
            .group_by(Book.id)
            .order_by(func.count(Borrowing.id).desc(), Book.title)
            .limit(limit)
        )
        return session.execute(stmt).all()
    
def borrowing_history():
    """Return every borrowing with its book and member, oldest first."""
    with Session(engine) as session:
        stmt = (
            select(Borrowing)
            .options(selectinload(Borrowing.book), selectinload(Borrowing.member))
            .order_by(Borrowing.checkout_date)
        )
        return session.scalars(stmt).all()

# ──────────────────────────────────────────
# UPDATE
# ──────────────────────────────────────────

def return_book(borrowing_id: int):
    """
    Mark a borrowing as returned.
    Sets return_date to today and increments book.available_copies by 1.
    Raises ValueError if the borrowing is not found or already returned.
    """
    with Session(engine, expire_on_commit=False) as session:
        borrowing = session.get(Borrowing, borrowing_id)
        if borrowing is None:
            raise ValueError(f"No book found with ID {borrowing_id}")
        if borrowing.return_date is not None:
            raise ValueError("This book has already been returned")
        
        borrowing.return_date = date.today()
        borrowing.book.available_copies += 1
        session.commit()
        return borrowing


def update_member_email(member_id: int, new_email: str):
    """Update the email address for a member. Returns the updated Member object."""
    with Session(engine, expire_on_commit=False) as session:
        member = session.get(Member, member_id)
        if member is None:
            raise ValueError(F"No member found with ID {member_id}")
        member.email = new_email
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            raise ValueError(f"The email {new_email} is already in use")
        return member
            


# ──────────────────────────────────────────
# DELETE
# ──────────────────────────────────────────

def delete_book(book_id: int):
    """
    Delete a book from the database.
    Raises ValueError if the book has any active (unreturned) borrowings.
    """
    with Session(engine) as session:
        book = session.get(Book, book_id)
        if book is None:
            raise ValueError(f"No book found with ID {book_id}")
        
        for borrowing in book.borrowings:
            if borrowing.return_date is None:
                raise ValueError(f"{book.title} is currently borrowed")
            
        session.delete(book)
        session.commit()


def delete_member(member_id: int):
    """
    Delete a member from the database.
    Raises ValueError if the member has any active (unreturned) borrowings.
    """
    with Session(engine) as session:
        member = session.get(Member, member_id)
        if member is None:
            raise ValueError(f"No member found with ID {member_id}")
        
        for borrowing in member.borrowings:
            if borrowing.return_date is None:
                raise ValueError(f"{member.name} still has a borrowed book")
            
        session.delete(member)
        session.commit()

