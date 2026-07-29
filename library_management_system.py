"""
LIBRARY MANAGEMENT SYSTEM
--------------------------
A console-based Library Management System built with core Python only.

Features:
- Add / remove / search books
- Register / remove members (borrowers)
- Issue and return books, with due dates and automatic fine calculation
- View overdue books
- View a member's currently borrowed books
- All data is saved to a JSON file (library_data.json) so it persists
  between runs -- no database required.

Run:
    python library_management_system.py
"""

import json
import os
from datetime import datetime, timedelta

DATA_FILE = "library_data.json"
LOAN_PERIOD_DAYS = 14      # how many days a book can be borrowed for
FINE_PER_DAY = 5           # fine charged per day overdue (in currency units)


# ----------------------------------------------------------------------
# MODELS
# ----------------------------------------------------------------------

class Book:
    def __init__(self, book_id, title, author, isbn, total_copies=1, available_copies=None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.isbn = isbn
        self.total_copies = total_copies
        self.available_copies = available_copies if available_copies is not None else total_copies

    def to_dict(self):
        return self.__dict__

    @staticmethod
    def from_dict(data):
        return Book(**data)


class Member:
    def __init__(self, member_id, name, email, phone=""):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.phone = phone

    def to_dict(self):
        return self.__dict__

    @staticmethod
    def from_dict(data):
        return Member(**data)


class Loan:
    def __init__(self, loan_id, book_id, member_id, issue_date, due_date, return_date=None):
        self.loan_id = loan_id
        self.book_id = book_id
        self.member_id = member_id
        self.issue_date = issue_date
        self.due_date = due_date
        self.return_date = return_date

    def to_dict(self):
        return self.__dict__

    @staticmethod
    def from_dict(data):
        return Loan(**data)


# ----------------------------------------------------------------------
# CORE LIBRARY CLASS
# ----------------------------------------------------------------------

class Library:
    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self.books = {}
        self.members = {}
        self.loans = {}
        self.next_book_id = 1
        self.next_member_id = 1
        self.next_loan_id = 1
        self.load_data()

    # ---------- Persistence ----------
    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, "r") as f:
                data = json.load(f)
            self.books = {int(k): Book.from_dict(v) for k, v in data.get("books", {}).items()}
            self.members = {int(k): Member.from_dict(v) for k, v in data.get("members", {}).items()}
            self.loans = {int(k): Loan.from_dict(v) for k, v in data.get("loans", {}).items()}
            self.next_book_id = data.get("next_book_id", 1)
            self.next_member_id = data.get("next_member_id", 1)
            self.next_loan_id = data.get("next_loan_id", 1)

    def save_data(self):
        data = {
            "books": {k: v.to_dict() for k, v in self.books.items()},
            "members": {k: v.to_dict() for k, v in self.members.items()},
            "loans": {k: v.to_dict() for k, v in self.loans.items()},
            "next_book_id": self.next_book_id,
            "next_member_id": self.next_member_id,
            "next_loan_id": self.next_loan_id,
        }
        with open(self.data_file, "w") as f:
            json.dump(data, f, indent=2)

    # ---------- Book management ----------
    def add_book(self, title, author, isbn, copies=1):
        book = Book(self.next_book_id, title, author, isbn, copies, copies)
        self.books[self.next_book_id] = book
        self.next_book_id += 1
        self.save_data()
        return book

    def remove_book(self, book_id):
        if book_id in self.books:
            del self.books[book_id]
            self.save_data()
            return True
        return False

    def search_books(self, keyword):
        keyword = keyword.lower()
        return [b for b in self.books.values()
                if keyword in b.title.lower()
                or keyword in b.author.lower()
                or keyword in b.isbn.lower()]

    # ---------- Member management ----------
    def register_member(self, name, email, phone=""):
        member = Member(self.next_member_id, name, email, phone)
        self.members[self.next_member_id] = member
        self.next_member_id += 1
        self.save_data()
        return member

    def remove_member(self, member_id):
        if member_id in self.members:
            del self.members[member_id]
            self.save_data()
            return True
        return False

    # ---------- Loan management ----------
    def issue_book(self, book_id, member_id):
        book = self.books.get(book_id)
        member = self.members.get(member_id)
        if not book:
            return None, "Book not found."
        if not member:
            return None, "Member not found."
        if book.available_copies <= 0:
            return None, "No copies available right now."

        issue_date = datetime.now()
        due_date = issue_date + timedelta(days=LOAN_PERIOD_DAYS)
        loan = Loan(
            self.next_loan_id, book_id, member_id,
            issue_date.strftime("%Y-%m-%d"), due_date.strftime("%Y-%m-%d")
        )
        self.loans[self.next_loan_id] = loan
        self.next_loan_id += 1
        book.available_copies -= 1
        self.save_data()
        return loan, "Book issued successfully."

    def return_book(self, loan_id):
        loan = self.loans.get(loan_id)
        if not loan:
            return None, "Loan record not found."
        if loan.return_date:
            return None, "This book has already been returned."

        loan.return_date = datetime.now().strftime("%Y-%m-%d")
        book = self.books.get(loan.book_id)
        if book:
            book.available_copies += 1

        fine = self.calculate_fine(loan)
        self.save_data()
        msg = "Book returned successfully."
        if fine > 0:
            msg += f" Overdue fine: {fine}"
        return loan, msg

    def calculate_fine(self, loan):
        due = datetime.strptime(loan.due_date, "%Y-%m-%d")
        returned = datetime.strptime(loan.return_date, "%Y-%m-%d") if loan.return_date else datetime.now()
        overdue_days = (returned - due).days
        return max(0, overdue_days) * FINE_PER_DAY

    def overdue_loans(self):
        today = datetime.now()
        result = []
        for loan in self.loans.values():
            if not loan.return_date:
                due = datetime.strptime(loan.due_date, "%Y-%m-%d")
                if today > due:
                    result.append(loan)
        return result

    def active_loans_for_member(self, member_id):
        return [l for l in self.loans.values() if l.member_id == member_id and not l.return_date]


# ----------------------------------------------------------------------
# COMMAND-LINE INTERFACE
# ----------------------------------------------------------------------

def print_menu():
    print("\n===== LIBRARY MANAGEMENT SYSTEM =====")
    print(" 1. Add Book")
    print(" 2. Remove Book")
    print(" 3. List All Books")
    print(" 4. Search Books")
    print(" 5. Register Member")
    print(" 6. Remove Member")
    print(" 7. List All Members")
    print(" 8. Issue Book")
    print(" 9. Return Book")
    print("10. View Overdue Books")
    print("11. View Member's Active Loans")
    print(" 0. Exit")


def safe_int(prompt):
    """Keep asking until the user gives a valid integer."""
    while True:
        val = input(prompt).strip()
        try:
            return int(val)
        except ValueError:
            print("Please enter a valid number.")


def main():
    lib = Library()
    print("Library data loaded. (Stored in 'library_data.json')")

    while True:
        print_menu()
        choice = input("Enter choice: ").strip()

        if choice == "1":
            title = input("Title: ").strip()
            author = input("Author: ").strip()
            isbn = input("ISBN: ").strip()
            copies_raw = input("Number of copies [1]: ").strip()
            copies = int(copies_raw) if copies_raw else 1
            book = lib.add_book(title, author, isbn, copies)
            print(f"Book added with ID {book.book_id}")

        elif choice == "2":
            book_id = safe_int("Book ID to remove: ")
            print("Removed." if lib.remove_book(book_id) else "Book not found.")

        elif choice == "3":
            if not lib.books:
                print("No books in the library yet.")
            for b in lib.books.values():
                print(f"[{b.book_id}] {b.title} by {b.author} | ISBN: {b.isbn} "
                      f"| Available: {b.available_copies}/{b.total_copies}")

        elif choice == "4":
            keyword = input("Search keyword (title/author/ISBN): ").strip()
            results = lib.search_books(keyword)
            if not results:
                print("No matching books found.")
            for b in results:
                print(f"[{b.book_id}] {b.title} by {b.author} | Available: {b.available_copies}/{b.total_copies}")

        elif choice == "5":
            name = input("Name: ").strip()
            email = input("Email: ").strip()
            phone = input("Phone (optional): ").strip()
            member = lib.register_member(name, email, phone)
            print(f"Member registered with ID {member.member_id}")

        elif choice == "6":
            member_id = safe_int("Member ID to remove: ")
            print("Removed." if lib.remove_member(member_id) else "Member not found.")

        elif choice == "7":
            if not lib.members:
                print("No members registered yet.")
            for m in lib.members.values():
                print(f"[{m.member_id}] {m.name} | {m.email} | {m.phone}")

        elif choice == "8":
            book_id = safe_int("Book ID: ")
            member_id = safe_int("Member ID: ")
            loan, msg = lib.issue_book(book_id, member_id)
            print(msg)
            if loan:
                print(f"Loan ID: {loan.loan_id} | Due date: {loan.due_date}")

        elif choice == "9":
            loan_id = safe_int("Loan ID: ")
            loan, msg = lib.return_book(loan_id)
            print(msg)

        elif choice == "10":
            overdue = lib.overdue_loans()
            if not overdue:
                print("No overdue books. Nice!")
            for l in overdue:
                book = lib.books.get(l.book_id)
                member = lib.members.get(l.member_id)
                fine = lib.calculate_fine(l)
                print(f"Loan {l.loan_id}: '{book.title if book else '?'}' "
                      f"borrowed by {member.name if member else '?'} "
                      f"| Due: {l.due_date} | Fine so far: {fine}")

        elif choice == "11":
            member_id = safe_int("Member ID: ")
            loans = lib.active_loans_for_member(member_id)
            if not loans:
                print("No active loans for this member.")
            for l in loans:
                book = lib.books.get(l.book_id)
                print(f"Loan {l.loan_id}: '{book.title if book else '?'}' | Due: {l.due_date}")

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid choice, please try again.")


if __name__ == "__main__":
    main()
