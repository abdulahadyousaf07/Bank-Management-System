import tkinter as tk
from tkinter import messagebox, simpledialog
from tkinter import ttk
from account import AccountManager
from deposit import deposit
from withdraw import withdraw
from loan import LoanManager
from database import get_db


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("900x600")
        self.style = ttk.Style(self)
        try:
            self.style.theme_use('clam')
        except Exception:
            pass

        # color palette and fonts
        primary = '#2c3e50'   # dark blue (original)
        accent = '#27ae60'    # green
        bg = '#f5f7fa'        # light grey
        card = '#ffffff'
        secondary = '#556270'
        font_family = 'Segoe UI'

        self.configure(bg=bg)
        # ttk styling
        self.style.configure('Header.TLabel', font=(font_family, 18, 'bold'), foreground=primary, background=bg)
        self.style.configure('SubHeader.TLabel', font=(font_family, 12), foreground=secondary, background=bg)
        self.style.configure('Accent.TButton', font=(font_family, 10, 'bold'))
        self.style.configure('TButton', padding=6)
        self.style.configure('Card.TFrame', background=card)
        self.style.configure('TLabel', background=bg)
        self.style.configure('Treeview', font=(font_family, 10), rowheight=22)
        self.style.configure('Treeview.Heading', font=(font_family, 11, 'bold'))

        self.db = get_db()
        self.am = AccountManager(self.db)
        self.lm = LoanManager(self.db)

        # Top navigation
        nav = ttk.Frame(self)
        nav.pack(side=tk.TOP, fill=tk.X)

        btns = [
            ("Dashboard", lambda: self.show_frame('dashboard')),
            ("Create Account", lambda: self.show_frame('createaccount')),
            ("Accounts", lambda: self.show_frame('accounts')),
            ("Transactions", lambda: self.show_frame('transactions')),
            ("Loans", lambda: self.show_frame('loans')),
            ("Process Monthly", self.process_monthly),
            ("Exit", self.quit),
        ]

        for text, cmd in btns:
            b = ttk.Button(nav, text=text, command=cmd, style='Accent.TButton')
            b.pack(side=tk.LEFT, padx=6, pady=6)

        # Container for pages
        container = ttk.Frame(self)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.frames = {}
        for F in (DashboardPage, CreateAccountPage, AccountsPage, TransactionsPage, LoansPage):
            page = F(container, self)
            key = F.__name__.lower().replace('page', '')
            self.frames[key] = page
            page.grid(row=0, column=0, sticky='nsew')

        self.show_frame('dashboard')

    def show_frame(self, name: str):
        frame = self.frames.get(name)
        if not frame:
            return
        frame.tkraise()
        # call refresh if available
        if hasattr(frame, 'refresh'):
            frame.refresh()
        # call on_show hook if present (for focus)
        if hasattr(frame, 'on_show'):
            try:
                frame.on_show()
            except Exception:
                pass

    def process_monthly(self):
        summary = self.lm.process_monthly_payments()
        if not summary:
            messagebox.showinfo('Monthly', 'No loans processed')
        else:
            lines = [f"Loan {lid}: charged {info['paid']:.2f} from acc {info['account_id']}" for lid, info in summary.items()]
            messagebox.showinfo('Monthly Summary', '\n'.join(lines))
        # refresh pages
        for p in self.frames.values():
            if hasattr(p, 'refresh'):
                p.refresh()


class DashboardPage(ttk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Dashboard', style='Header.TLabel').pack(anchor=tk.W)
        self.summary = ttk.Label(self, text='', style='SubHeader.TLabel', anchor=tk.W, justify=tk.LEFT)
        self.summary.pack(fill=tk.X, pady=8)

    def refresh(self):
        accounts = self.app.am.list_accounts()
        loans = self.app.lm.list_loans()
        total_bal = sum(a.balance for a in accounts)
        total_loans = sum(float(L['outstanding']) for L in loans)
        text = f"Accounts: {len(accounts)}\nTotal balance: {total_bal:.2f}\nActive loans: {len(loans)}\nTotal outstanding: {total_loans:.2f}"
        self.summary.config(text=text)


class CreateAccountPage(ttk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Create Account', style='Header.TLabel').pack(anchor=tk.W)
        frm = ttk.Frame(self)
        frm.pack(pady=10)
        ttk.Label(frm, text='Name:').grid(row=0, column=0, sticky=tk.W)
        self.name = ttk.Entry(frm, width=30)
        self.name.grid(row=0, column=1)
        ttk.Label(frm, text='Initial deposit:').grid(row=1, column=0, sticky=tk.W)
        self.initial = ttk.Entry(frm, width=20)
        self.initial.grid(row=1, column=1)
        ttk.Button(frm, text='Create', command=self.create, style='Accent.TButton').grid(row=2, column=0, columnspan=2, pady=8)

    def on_show(self):
        # focus name field when page shown
        self.name.focus_set()

    def create(self):
        n = self.name.get().strip()
        try:
            init = float(self.initial.get() or 0)
        except ValueError:
            messagebox.showerror('Error', 'Initial deposit must be numeric')
            return
        if not n:
            messagebox.showerror('Error', 'Name required')
            return
        acc = self.app.am.create_account(n, init)
        # Show a focused modal with only the created account details
        dlg = tk.Toplevel(self)
        dlg.title('Account Created')
        dlg.transient(self)
        dlg.grab_set()
        ttk.Label(dlg, text='Account Created', style='Header.TLabel').pack(pady=8, padx=12)
        info = f"ID: {acc.id}\nName: {acc.name}\nBalance: {acc.balance:.2f}\nCreated: {acc.created_at}"
        ttk.Label(dlg, text=info, style='SubHeader.TLabel', justify=tk.LEFT).pack(padx=12, pady=8)
        btns = ttk.Frame(dlg)
        btns.pack(pady=8)
        ttk.Button(btns, text='Close', command=dlg.destroy).pack(side=tk.LEFT, padx=6)
        ttk.Button(btns, text='View All Accounts', command=lambda: (dlg.destroy(), self.app.show_frame('accounts'))).pack(side=tk.LEFT, padx=6)
        self.name.delete(0, tk.END)
        self.initial.delete(0, tk.END)


class AccountsPage(ttk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Accounts', style='Header.TLabel').pack(anchor=tk.W)
        cols = ('id', 'name', 'balance')
        self.tree = ttk.Treeview(self, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c.title())
            self.tree.column(c, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True, pady=6)
        # alternating row colors for readability
        try:
            self.tree.tag_configure('odd', background='#ffffff')
            self.tree.tag_configure('even', background='#f7f9fb')
        except Exception:
            pass

    def refresh(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for i, a in enumerate(self.app.am.list_accounts()):
            tag = 'even' if i % 2 == 0 else 'odd'
            self.tree.insert('', tk.END, values=(a.id, a.name, f"{a.balance:.2f}"), tags=(tag,))


class TransactionsPage(ttk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Transactions', font=('Helvetica', 14)).pack(anchor=tk.W)
        frm = ttk.Frame(self)
        frm.pack(pady=10)
        ttk.Label(frm, text='Account ID:').grid(row=0, column=0, sticky=tk.W)
        self.acc = ttk.Entry(frm)
        self.acc.grid(row=0, column=1)
        ttk.Label(frm, text='Amount:').grid(row=1, column=0, sticky=tk.W)
        self.amt = ttk.Entry(frm)
        self.amt.grid(row=1, column=1)
        ttk.Button(frm, text='Deposit', command=self.do_deposit).grid(row=2, column=0, pady=6)
        ttk.Button(frm, text='Withdraw', command=self.do_withdraw).grid(row=2, column=1, pady=6)

    def do_deposit(self):
        try:
            aid = int(self.acc.get())
            amt = float(self.amt.get())
        except ValueError:
            messagebox.showerror('Error', 'Valid account id and amount required')
            return
        ok = deposit(aid, amt)
        messagebox.showinfo('Result', 'Deposit successful' if ok else 'Deposit failed')
        self.acc.delete(0, tk.END)
        self.amt.delete(0, tk.END)
        self.app.show_frame('accounts')

    def do_withdraw(self):
        try:
            aid = int(self.acc.get())
            amt = float(self.amt.get())
        except ValueError:
            messagebox.showerror('Error', 'Valid account id and amount required')
            return
        ok = withdraw(aid, amt)
        messagebox.showinfo('Result', 'Withdraw successful' if ok else 'Withdraw failed (insufficient)')
        self.acc.delete(0, tk.END)
        self.amt.delete(0, tk.END)
        self.app.show_frame('accounts')


class LoansPage(ttk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent)
        self.app = app
        ttk.Label(self, text='Loans', style='Header.TLabel').pack(anchor=tk.W)
        top = ttk.Frame(self)
        top.pack(fill=tk.X, pady=6)
        ttk.Label(top, text='Account ID:').grid(row=0, column=0)
        self.accid = ttk.Entry(top, width=10)
        self.accid.grid(row=0, column=1)
        ttk.Label(top, text='Type:').grid(row=0, column=2)
        self.ltype = tk.StringVar(value='home')
        ttk.OptionMenu(top, self.ltype, 'home', 'home', 'car').grid(row=0, column=3)
        ttk.Label(top, text='Principal:').grid(row=1, column=0)
        self.prin = ttk.Entry(top, width=12)
        self.prin.grid(row=1, column=1)
        ttk.Label(top, text='Years:').grid(row=1, column=2)
        self.years = ttk.Entry(top, width=6)
        self.years.grid(row=1, column=3)
        ttk.Label(top, text='Rate%:').grid(row=1, column=4)
        self.rate = ttk.Entry(top, width=8)
        self.rate.grid(row=1, column=5)
        ttk.Button(top, text='Apply', command=self.apply).grid(row=2, column=0, columnspan=2, pady=6)

        cols = ('id', 'account', 'type', 'outstanding', 'monthly')
        self.tree = ttk.Treeview(self, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c.title())
        self.tree.pack(fill=tk.BOTH, expand=True)
        try:
            self.tree.tag_configure('odd', background='#ffffff')
            self.tree.tag_configure('even', background='#f7f9fb')
        except Exception:
            pass

        payfrm = ttk.Frame(self)
        payfrm.pack(pady=6)
        ttk.Label(payfrm, text='Loan ID:').grid(row=0, column=0)
        self.payid = ttk.Entry(payfrm, width=10)
        self.payid.grid(row=0, column=1)
        ttk.Label(payfrm, text='Amount:').grid(row=0, column=2)
        self.payamt = ttk.Entry(payfrm, width=12)
        self.payamt.grid(row=0, column=3)
        ttk.Button(payfrm, text='Pay Now', command=self.pay_now).grid(row=0, column=4, padx=6)

    def refresh(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for i, L in enumerate(self.app.lm.list_loans()):
            tag = 'even' if i % 2 == 0 else 'odd'
            self.tree.insert('', tk.END, values=(L['id'], L['account_id'], L['loan_type'], f"{float(L['outstanding']):.2f}", f"{float(L['monthly_payment']):.2f}"), tags=(tag,))

    def apply(self):
        try:
            aid = int(self.accid.get())
            p = float(self.prin.get())
            yrs = int(self.years.get())
            rate = float(self.rate.get())
        except ValueError:
            messagebox.showerror('Error', 'Fill loan fields correctly')
            return
        subsidy = 0.0
        if self.ltype.get() == 'car':
            s = simpledialog.askfloat('Car subsidy', 'Enter subsidy amount (0 for none):', minvalue=0.0)
            subsidy = s or 0.0
        lid = self.app.lm.apply_loan(aid, self.ltype.get(), p, yrs * 12, rate, subsidy)
        if lid:
            messagebox.showinfo('Loan', f'Loan created {lid}')
        else:
            messagebox.showerror('Loan', 'Loan application failed')
        self.refresh()

    def pay_now(self):
        try:
            lid = int(self.payid.get())
            amt = float(self.payamt.get())
        except ValueError:
            messagebox.showerror('Error', 'Loan id and amount required')
            return
        ok = self.app.lm.pay_loan(lid, amt, use_account=True)
        messagebox.showinfo('Result', 'Payment successful' if ok else 'Payment failed')
        self.payid.delete(0, tk.END)
        self.payamt.delete(0, tk.END)
        self.refresh()


if __name__ == '__main__':
    app = App()
    app.mainloop()
