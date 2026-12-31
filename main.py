from pathlib import Path
import pandas as pd
from models import init_db
from crud import (
    add_book, add_author, add_member, checkout_book, return_book,
    list_books, search_books_by_title, find_books_by_author,
    list_member_borrowings, list_overdue_books, list_authors,
    update_member_email, delete_book, delete_member, most_popular_books,
    borrowing_history
)

def ask_text(prompt: str) -> str:
    """keep asking until the user types something."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This filed can't be empty.")
        
def ask_int(prompt: str) -> int:
    """Keep asking until hte user types a whole number."""
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Please enter a whole number.")

def handle_add_book():
    """Prompt for book details and add to the database."""
    title = ask_text("Title: ")
    isbn = ask_text("ISBN: ")
    
    year = input("Year published (Enter to skip): ").strip()
    while year and not year.isdecimal():
        year = input("Enter a whole number, or press Enter: ").strip()
        
    copies = ask_int("Available copies: ")
    while copies < 0:
        copies = ask_int("Copies can't be negative: ")
        
    for author in list_authors():
        print(f"ID {author.id}: {author.name}")
    author_id = ask_int("Author ID: ")
    
    try:
        book = add_book(title, isbn, int(year) if year else None,
                        copies, author_ids=[author_id])
        print(f"Added {book.title} (book ID {book.id})")
    except ValueError as error:
        print(error)


def handle_add_member():
    """Prompt for member details and register in the database."""
    name = ask_text("Name: ")
    email = ask_text("Email: ")
    while "@" not in email:
        email = ask_text("Please enter a valid email: ")
        
    try:
        member = add_member(name, email)
        print(f"Added {member.name} (member ID {member.id})")
    except ValueError as error:
        print(error)


def handle_search_books():
    """Prompt for a search term and display matching books."""
    title = ask_text("Title: ")
    books = search_books_by_title(title=title)
    if not books:
        print("No books found.")
        return
            
    for book in books:
        print(f"ID {book.id}: {book.title} ({book.available_copies} available)")   


def handle_checkout():
    """Prompt for book ID and member ID, then check out the book."""
    for book in list_books():
        if book.available_copies > 0:
            print(f"ID {book.id}: {book.title} ({book.available_copies} available)")
            
    book_id = ask_int("Book ID: ")
    member_id = ask_int("Member ID: ")
    
    try:
        loan = checkout_book(book_id, member_id)
        print(f"Checked out. Your borrowing ID is {loan.id}")
    except ValueError as error:
        print(error)
    


def handle_return():
    """Prompt for a borrowing ID and return the book."""
    borrowing_id = ask_int("Borrow ID: ")
    try:
        loan = return_book(borrowing_id)
        print(f"Returned {loan.book.id}")
    except ValueError as error:
        print(error)

def handle_member_borrowings():
    """Display all active borrowings for a member."""
    member_id = ask_int("Member ID: ")
    loans = list_member_borrowings(member_id)
    if not loans:
        print("No current borrowings. ")
        return
    for loan in loans:
        print(f"Borrowing ID {loan.id}: {loan.book.title} (checked out {loan.checkout_date})")


def handle_overdue():
    """Display all overdue borrowings."""
    loans = list_overdue_books()
    if not loans:
        print("No overdue books.")
        return
    for loan in loans:
        print(f"{loan.book.title} - borrowed by {loan.member.name} on {loan.checkout_date}")
        
def handle_report():
    """Display the most borrowed books."""
    results = most_popular_books()
    if not results:
        print("No borrowings yet.")
        return
    
    print("\nMost popular books")
    for title, times in results:
        print(f"{title}: borrowed {times} time(s)")
        
def handle_export():
    """Export the borrowing history to a CSV file."""
    rows = [
        {
            "borrowing_id": loan.id,
            "book": loan.book.title,
            "member": loan.member.name,
            "checkout_date": loan.checkout_date,
            "return_date": loan.return_date,
        }
        for loan in borrowing_history()
    ]
    if not rows:
        print("No borrowings to export.")
        return
    
    path = Path(__file__).with_name("borrowing_history.csv")
    try:
        pd.DataFrame(rows).to_csv(path, index=False)
        print(f"Exported {len(rows)} borrowings to {path.name}")
    except PermissionError:
        print("Couldn't save. Close the CSV file and try again.")



def main():
    init_db()

    while True:
        print("\n📚 Library Management System")
        print("1. Add a book")
        print("2. Add a member")
        print("3. Search books")
        print("4. Check out a book")
        print("5. Return a book")
        print("6. View member's borrowings")
        print("7. View overdue books")
        print("8. Exit")
        print("9. Add an author")
        print("10. List all books")
        print("11. Find books by author")
        print("12. Update a member's email")
        print("13. Remove a book")
        print("14. Remove a member")
        print("15. Most popular books report")
        print("16. Export borrowing history to CSV")

        choice = input("\nChoose an option (1-16): ").strip()

        if choice == "1":
            handle_add_book()
        elif choice == "2":
            handle_add_member()
        elif choice == "3":
            handle_search_books()
        elif choice == "4":
            handle_checkout()
        elif choice == "5":
            handle_return()
        elif choice == "6":
            handle_member_borrowings()
        elif choice == "7":
            handle_overdue()
        elif choice == "8":
            print("Goodbye!")
            break
        elif choice == "9":
            handle_add_author()
        elif choice == "10":
            handle_list_books()
        elif choice == "11":
            handle_find_by_author()
        elif choice == "12":
            handle_update_email()
        elif choice == "13":
            handle_delete_book()
        elif choice == "14":
            handle_delete_member()
        elif choice == "15":
            handle_report()
        elif choice == "16":
            handle_export()
        else:
            print("Invalid choice. Please enter 1-16.")
            
        input("\nPress Enter to continue...")

def handle_add_author():
    """Prompt for author details and add them to the database."""
    name = ask_text("Name: ")
    bio = input("Bio (Enter to skip): ").strip()
    author = add_author(name, bio or None)
    print(f"Added {author.name} (author ID {author.id})")
    
def handle_list_books():
    """Display every book with its authors and available copies."""
    books = list_books()
    if not books:
        print("No books found.")
        return
    
    for book in books:
        names = ", ".join(author.name for author in book.authors)
        print(f"ID {book.id}: {book.title} by {names} ({book.available_copies} available)")
        
def handle_find_by_author():
    """Prompt for an author name and display their books."""
    name = ask_text("Author name: ")
    books = find_books_by_author(name)
    if not books:
        print("No books found for that author.")
        return
    
    for book in books:
        print(f"ID {book.id}: {book.title} ({book.available_copies} available)")
        
def handle_update_email():
    """Prompt for a member ID and new email, then update it."""
    member_id = ask_int("Member ID: ")
    new_email = ask_text("Member email: ")
    while "@" not in new_email:
        new_email = ask_text("Please include @ in the email: ")
        
    try:
        member = update_member_email(member_id, new_email)
        print(f"Updated {member.id}'s email to {member.email}")
    except ValueError as error:
        print(error)
        
def handle_delete_book():
    """Prompt for a book ID and remove the book."""
    for book in list_books():
        print(f"ID {book.id}: {book.title}")
        
    book_id = ask_int("Book ID to remove: ")
    try:
        delete_book(book_id)
        print("Book removed.")
    except ValueError as error:
        print(error)
        
def handle_delete_member():
    """Prompt for member and remove the member."""
    member_id = ask_int("Member ID to remove: ")
    try:
        delete_member(member_id)
        print("Member removed")
    except ValueError as error:
        print(error)

if __name__ == "__main__":
    main()