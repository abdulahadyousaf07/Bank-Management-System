Bank Management System (OOP, SQLite)

This is a minimal Python bank management system implemented with OOP and SQLite.

Quick start

1. Ensure Python 3.10+ is installed.
2. Run the CLI:

```bash
python main.py
```

Features

- Create accounts
- Deposit and withdraw
- Apply for loans (home, car) with optional car subsidy
- Persistent storage in `bank.db`

Modules

- `database.py` - SQLite wrapper and schema
- `account.py` - `Account` and `AccountManager`
- `deposit.py` / `withdraw.py` - operations
- `loan.py` - `LoanManager`
- `main.py` - interactive CLI

Notes

No external packages are required; SQLite is used for persistence. The database file `bank.db` will be created in the project folder on first run.
