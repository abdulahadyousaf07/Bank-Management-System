from account import AccountManager
from deposit import deposit
from withdraw import withdraw
from loan import LoanManager
from database import get_db


def main_menu():
    db = get_db()
    am = AccountManager(db)
    lm = LoanManager(db)

    while True:
        print("\n=== Bank Management System ===")
        print("1) Create new account")
        print("2) Show all accounts")
        print("3) Deposit")
        print("4) Withdraw")
        print("5) Apply loan (home/car)")
        print("6) Show loans")
        print("7) Pay loan now")
        print("8) Process monthly loan payments")
        print("9) Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            name = input("Account holder name: ").strip()
            try:
                init = float(input("Initial deposit (0): ") or 0)
            except ValueError:
                init = 0.0
            acc = am.create_account(name, init)
            print(f"Created account ID={acc.id} for {acc.name} with balance {acc.balance}")
        elif choice == "2":
            accts = am.list_accounts()
            for a in accts:
                print(f"ID={a.id} | {a.name} | Balance={a.balance} | Created={a.created_at}")
        elif choice == "3":
            try:
                aid = int(input("Account ID: "))
                amt = float(input("Amount to deposit: "))
            except ValueError:
                print("Invalid input")
                continue
            note = input("Note (optional): ")
            ok = deposit(aid, amt, note)
            print("Deposit successful" if ok else "Deposit failed")
        elif choice == "4":
            try:
                aid = int(input("Account ID: "))
                amt = float(input("Amount to withdraw: "))
            except ValueError:
                print("Invalid input")
                continue
            note = input("Note (optional): ")
            ok = withdraw(aid, amt, note)
            print("Withdraw successful" if ok else "Withdraw failed (insufficient funds or invalid)")
        elif choice == "5":
            try:
                aid = int(input("Account ID: "))
                ltype = input("Loan type (home/car): ").strip().lower()
                principal = float(input("Principal amount: "))
                term_years = int(input("Term (years): "))
                rate = float(input("Annual interest rate (percent): "))
            except ValueError:
                print("Invalid input")
                continue
            subsidy = 0.0
            if ltype == "car":
                s = input("Apply car subsidy amount (0 for none): ")
                try:
                    subsidy = float(s or 0)
                except ValueError:
                    subsidy = 0.0
            loan_id = lm.apply_loan(aid, ltype, principal, term_years * 12, rate, subsidy)
            if loan_id:
                print(f"Loan created with ID {loan_id}")
            else:
                print("Loan application failed")
        elif choice == "6":
            aid = input("Show loans for account ID (blank for all): ").strip()
            if aid:
                try:
                    loans = lm.list_loans(int(aid))
                except ValueError:
                    print("Invalid account id")
                    continue
            else:
                loans = lm.list_loans()
            for L in loans:
                print(f"Loan ID={L['id']} | Acc={L['account_id']} | Type={L['loan_type']} | Principal={L['principal']} | Monthly={L['monthly_payment']:.2f} | Outstanding={L['outstanding']:.2f}")
        elif choice == "7":
            try:
                lid = int(input("Loan ID to pay: "))
                amt = float(input("Amount to pay: "))
            except ValueError:
                print("Invalid input")
                continue
            ok = lm.pay_loan(lid, amt, use_account=True)
            print("Payment successful" if ok else "Payment failed")
        elif choice == "8":
            summary = lm.process_monthly_payments()
            if not summary:
                print("No active loans to process")
            else:
                for lid, info in summary.items():
                    print(f"Loan {lid}: charged {info['paid']:.2f} from account {info['account_id']}, outstanding {info['outstanding']:.2f}")
        elif choice == "9":
            print("Goodbye")
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":
    main_menu()