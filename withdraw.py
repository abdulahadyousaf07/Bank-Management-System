from account import AccountManager
from database import get_db


def withdraw(account_id: int, amount: float, note: str = "") -> bool:
	if amount <= 0:
		return False
	db = get_db()
	mgr = AccountManager(db)
	acc = mgr.get_account(account_id)
	if not acc:
		return False
	if acc.balance < amount:
		return False
	mgr.update_balance(account_id, -float(amount))
	mgr.record_transaction(account_id, "withdraw", float(amount), note or "withdraw")
	return True


if __name__ == "__main__":
	print("Run this module via main.py")

