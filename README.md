Bank Management System (OOP + SQLite)

Concept: Object-Oriented Design with Persistent Storage (OOP + SQLite)

Overview

This is a concise, demo-quality bank management system implemented in Python using object-oriented design and SQLite for persistence. It provides a simple CLI and a polished tkinter GUI for creating accounts, processing deposits/withdrawals, and managing loans.

Quick start

1. Ensure Python 3.10+ is installed.
2. Launch the GUI (recommended for demos):

```bash
python main_ui.py
```

Or run the CLI:

```bash
python main.py
```

Key features

- Create and view accounts
- Deposit and withdraw funds
- Apply for loans (home/car) with optional car subsidy
- Automatic monthly loan payment processing (debited from account, allows overdraft)
- Manual loan payments at any time
- Simple persistence in `bank.db` (SQLite) — no external DB required

Files / modules

- `database.py` — lightweight SQLite wrapper and schema initialization
- `account.py` — `Account` dataclass and `AccountManager` for account operations
- `deposit.py`, `withdraw.py` — simple operation helpers
- `loan.py` — `LoanManager` with loan application, payments, and monthly processing
- `main.py` — terminal-based CLI
- `main_ui.py` — polished tkinter GUI (preferred for demos)

Notes for demos

- The GUI is designed for presentation: navigation buttons, clear pages, and styled tables.
- For safety, this demo allows overdraft when auto-charging loans so you can demonstrate behavior; adapt rules to your business logic as needed.

Next steps (suggested)

- Add input validation and unit tests
- Add scheduled background job for automated monthly processing
- Brand the GUI with logos and custom colors for presentations

License

This repository is a demo; adapt and reuse as desired.
