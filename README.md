# Library Management System

A command-line app for managing a small library's books, authors,
members and borrowings, built with Python, SQLite and SQLAlchemy 2.0.

## ERD

```mermaid
erDiagram
    BOOKS ||--o{ BOOK_AUTHORS : has
    AUTHORS ||--o{ BOOK_AUTHORS : writes
    BOOKS ||--o{ BORROWINGS : "is borrowed in"
    MEMBERS ||--o{ BORROWINGS : makes

    BOOKS {
        int id PK
        string title
        string isbn UK
        int year_published
        int available_copies
    }
    AUTHORS {
        int id PK
        string name
        string bio
    }
    BOOK_AUTHORS {
        int book_id PK, FK
        int author_id PK, FK
    }
    MEMBERS {
        int id PK
        string name
        string email UK
        date membership_date
    }
    BORROWINGS {
        int id PK
        int book_id FK
        int member_id FK
        date checkout_date
        date return_date
    }
```

## Setup

```bash
pip install -r requirements.txt
python seed.py
python main.py
```

To reset the sample data, delete `library.db` and run `python seed.py` again.

## Usage

Choose a number from the menu and follow the prompts.

- **Books:** add (1), search by title (3), list all (10), find by author (11), remove (13)
- **Members:** add (2), update email (12), remove (14)
- **Borrowing:** check out (4), return (5), view a member's loans (6), view overdue (7)
- **Other:** add an author (9), exit (8)
- **Reports:** most popular books (15), export borrowing history to CSV (16)

Overdue detection and these two reports are extras beyond the requirements.

## Design Decisions

- Borrowings are their own model, so a member can borrow the same book again.
- A loan is overdue if it is unreturned and more than 14 days old.
- Books on loan and members with active loans can't be removed.
- Removing a book or member also removes their returned loan history.
- A book with 0 available copies can't be checked out.
## Testing

Tested manually from the menu, including unknown IDs, duplicate
emails, and removing a borrowed book or an active member.