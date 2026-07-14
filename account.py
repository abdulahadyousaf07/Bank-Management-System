from dataclasses import dataclass
from typing import List, Optional
from database import get_db, now_iso


@dataclass
class Account:
    id: int
    name: str
    balance: float
    created_at: str


class AccountManager:
    def __init__(self, db=None):
        self.db = db or get_db()

    def create_account(self, name: str, initial_deposit: float = 0.0) -> Account:
        created_at = now_iso()
        cur = self.db.execute(
            "INSERT INTO accounts (name, balance, created_at) VALUES (?, ?, ?)",
            (name, float(initial_deposit), created_at),
        )
        account_id = cur.lastrowid
        if initial_deposit:
            self.db.execute(
                "INSERT INTO transactions (account_id, type, amount, timestamp, note) VALUES (?, ?, ?, ?, ?)",
                (account_id, "deposit", float(initial_deposit), created_at, "initial deposit"),
            )
        self.db.commit()
        return Account(id=account_id, name=name, balance=float(initial_deposit), created_at=created_at)

    def get_account(self, account_id: int) -> Optional[Account]:
        row = self.db.fetchone("SELECT * FROM accounts WHERE id = ?", (account_id,))
        if not row:
            return None
        return Account(id=row["id"], name=row["name"], balance=row["balance"], created_at=row["created_at"])

    def list_accounts(self) -> List[Account]:
        rows = self.db.fetchall("SELECT * FROM accounts ORDER BY id")
        return [Account(id=r["id"], name=r["name"], balance=r["balance"], created_at=r["created_at"]) for r in rows]

    def update_balance(self, account_id: int, amount: float) -> bool:
        return self._update_balance_internal(account_id, amount, allow_overdraft=False)

    def _update_balance_internal(self, account_id: int, amount: float, allow_overdraft: bool) -> bool:
        acc = self.get_account(account_id)
        if not acc:
            return False
        new_balance = acc.balance + amount
        if not allow_overdraft and new_balance < 0:
            return False
        self.db.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_balance, account_id))
        self.db.commit()
        return True

    def update_balance(self, account_id: int, amount: float, allow_overdraft: bool = False) -> bool:
        """Update balance by amount. If allow_overdraft is False, prevents negative balances."""
        return self._update_balance_internal(account_id, amount, allow_overdraft)

    def record_transaction(self, account_id: int, ttype: str, amount: float, note: str = "") -> None:
        self.db.execute(
            "INSERT INTO transactions (account_id, type, amount, timestamp, note) VALUES (?, ?, ?, ?, ?)",
            (account_id, ttype, float(amount), now_iso(), note),
        )
        self.db.commit()
