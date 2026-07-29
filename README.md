# Library Management System (Python, OOP + File Storage)

A console-based Library Management System built entirely with **core Python** — no external libraries or frameworks required.

## Features
- Add, remove, list, and search books (by title, author, or ISBN)
- Register and remove members (borrowers)
- Issue books to members with automatic due-date calculation (14-day loan period)
- Return books with automatic overdue fine calculation (₹5/day)
- View all currently overdue books across the library
- View a specific member's active (currently borrowed) loans
- All data persists automatically in `library_data.json` — no database setup needed

## How It's Built
- **OOP design**: `Book`, `Member`, and `Loan` are separate classes; `Library` is the controller class that manages all operations and persistence.
- **File storage**: data is serialized to/from JSON on every change, so your library survives across program restarts.
- **CLI interface**: a simple numbered menu loop (`main()`) drives all interactions.

## How to Run
```bash
python library_management_system.py
```

No installation needed — just Python 3.6+.

## Example Session
1. Choose `1` to add a book (title, author, ISBN, number of copies)
2. Choose `5` to register a member
3. Choose `8` to issue a book to a member — you'll get a Loan ID and due date
4. Choose `9` and enter the Loan ID to return a book — any overdue fine is shown automatically
5. Choose `10` anytime to see all currently overdue books

## Possible Extensions (good talking points for interviews)
- Swap JSON storage for SQLite using the same class structure
- Add a `datetime`-based reminder system for books due soon
- Wrap the `Library` class in a FastAPI or Flask app for a web interface
- Add user authentication (librarian vs member roles)
"# Library-Management-System-Project" 
