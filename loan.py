from typing import List, Optional, Dict
from database import get_db, now_iso
from account import AccountManager


def _monthly_payment(principal: float, annual_rate: float, term_months: int) -> float:
	if term_months <= 0:
		return 0.0
	r = annual_rate / 12.0 / 100.0
	if r == 0:
		return principal / term_months
	factor = (r * (1 + r) ** term_months) / ((1 + r) ** term_months - 1)
	return principal * factor


class LoanManager:
	def __init__(self, db=None):
		self.db = db or get_db()

	def apply_loan(self, account_id: int, loan_type: str, principal: float, term_months: int, annual_rate: float, subsidy: float = 0.0) -> Optional[int]:
		# subsidy reduces principal for car subsidy or as specified
		principal = float(principal) - float(subsidy or 0)
		if principal <= 0:
			return None
		monthly = _monthly_payment(principal, float(annual_rate), int(term_months))
		created = now_iso()
		cur = self.db.execute(
			"INSERT INTO loans (account_id, loan_type, principal, term_months, annual_rate, monthly_payment, outstanding, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
			(account_id, loan_type, principal, term_months, annual_rate, monthly, principal, created),
		)
		loan_id = cur.lastrowid
		self.db.commit()
		return loan_id

	def list_loans(self, account_id: Optional[int] = None) -> List[Dict]:
		if account_id:
			rows = self.db.fetchall("SELECT * FROM loans WHERE account_id = ?", (account_id,))
		else:
			rows = self.db.fetchall("SELECT * FROM loans ORDER BY id")
		out = []
		for r in rows:
			out.append({
				"id": r["id"],
				"account_id": r["account_id"],
				"loan_type": r["loan_type"],
				"principal": r["principal"],
				"term_months": r["term_months"],
				"annual_rate": r["annual_rate"],
				"monthly_payment": r["monthly_payment"],
				"outstanding": r["outstanding"],
				"created_at": r["created_at"],
			})
		return out

	def get_loan(self, loan_id: int) -> Optional[Dict]:
		r = self.db.fetchone("SELECT * FROM loans WHERE id = ?", (loan_id,))
		if not r:
			return None
		return {
			"id": r["id"],
			"account_id": r["account_id"],
			"loan_type": r["loan_type"],
			"principal": r["principal"],
			"term_months": r["term_months"],
			"annual_rate": r["annual_rate"],
			"monthly_payment": r["monthly_payment"],
			"outstanding": r["outstanding"],
			"created_at": r["created_at"],
		}

	def make_payment(self, loan_id: int, amount: float) -> bool:
		loan = self.get_loan(loan_id)
		if not loan:
			return False
		outstanding = float(loan["outstanding"])
		if amount <= 0 or outstanding <= 0:
			return False
		new_out = max(0.0, outstanding - float(amount))
		self.db.execute("UPDATE loans SET outstanding = ? WHERE id = ?", (new_out, loan_id))
		self.db.commit()
		return True

	def pay_loan(self, loan_id: int, amount: float, use_account: bool = True) -> bool:
		"""Pay a loan by reducing outstanding. If use_account is True, deduct from the linked account (allows overdraft)."""
		loan = self.get_loan(loan_id)
		if not loan:
			return False
		if amount <= 0:
			return False
		acc_id = int(loan["account_id"])
		am = AccountManager(self.db)
		# attempt to debit account (allow overdraft so loan can be taken even if balance insufficient)
		if use_account:
			debited = am.update_balance(acc_id, -float(amount), allow_overdraft=True)
			if not debited:
				return False
			am.record_transaction(acc_id, "loan_payment", float(amount), f"loan:{loan_id}")
		# reduce outstanding
		outstanding = float(loan["outstanding"])
		paid = min(outstanding, float(amount))
		new_out = max(0.0, outstanding - paid)
		self.db.execute("UPDATE loans SET outstanding = ? WHERE id = ?", (new_out, loan_id))
		self.db.commit()
		return True

	def process_monthly_payments(self) -> Dict[int, Dict]:
		"""Process monthly payments for all active loans. Returns a summary per loan id."""
		summary: Dict[int, Dict] = {}
		rows = self.db.fetchall("SELECT * FROM loans WHERE outstanding > 0")
		am = AccountManager(self.db)
		for r in rows:
			loan_id = r["id"]
			acc_id = r["account_id"]
			monthly = float(r["monthly_payment"])
			outstanding = float(r["outstanding"])
			to_pay = min(monthly, outstanding)
			# debit account, allow overdraft
			am.update_balance(acc_id, -to_pay, allow_overdraft=True)
			am.record_transaction(acc_id, "loan_payment", float(to_pay), f"monthly:{loan_id}")
			new_out = max(0.0, outstanding - to_pay)
			self.db.execute("UPDATE loans SET outstanding = ? WHERE id = ?", (new_out, loan_id))
			summary[loan_id] = {
				"account_id": acc_id,
				"paid": to_pay,
				"outstanding": new_out,
			}
		self.db.commit()
		return summary


if __name__ == "__main__":
	print("Loan manager module")

