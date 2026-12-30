import json
from models import init_db
from crud import add_author, add_book, add_member, checkout_book, return_book
from datetime import date
from sqlalchemy.orm import Session
from models import init_db, engine, Borrowing
from crud import add_author, add_book, add_member, list_books
from pathlib import Path


def seed():
    """Load sample data from sample_data.json and insert it into the database."""
    init_db()
    
    if list_books():
        print("Dtabse already has data, Skipping seed.")
        return

    with open(Path(__file__).with_name("sample_data.json")) as f:
        data = json.load(f)

    author_ids = {}
    for item in data["authors"]:
        author = add_author(item["name"], item["bio"])
        author_ids[item["name"]] = author.id
        
    book_ids = {}
    for item in data["books"]:
        book = add_book(
            item["title"],
            item["isbn"],
            item["year_published"],
            item["available_copies"],
            author_ids=[author_ids[name] for name in item["authors"]],
        )
        book_ids[item["isbn"]] = book.id
    member_ids = {}
    for item in data["members"]:
        member = add_member(item["name"], item["email"])
        member_ids[item["email"]] = member.id
    with Session(engine) as session:
        for item in data["borrowings"]:
           returned = item["return_date"]
           session.add(Borrowing(
               book_id=book_ids[item["book_isbn"]],
               member_id=member_ids[item["member_email"]],
               checkout_date=date.fromisoformat(item["checkout_date"]),
               return_date=date.fromisoformat(returned) if returned else None,
           ))
        session.commit()

    print("Seed complete!")


if __name__ == "__main__":
    seed()