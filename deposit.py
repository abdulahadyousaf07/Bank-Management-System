from account import AccountManager
from database import get_db, now_iso


def deposit(account_id: int, amount: float, note: str = "") -> bool:
	if amount <= 0:
		return False
	db = get_db()
	mgr = AccountManager(db)
	acc = mgr.get_account(account_id)
	if not acc:
		return False
	mgr.update_balance(account_id, float(amount))
	mgr.record_transaction(account_id, "deposit", float(amount), note or "deposit")
	return True


if __name__ == "__main__":
	print("Run this module via main.py")
