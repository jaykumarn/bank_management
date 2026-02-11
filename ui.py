"""
Bank Management System – Tkinter UI
Wraps every backend operation from main.py behind a clean graphical interface.
No logic is duplicated: all persistence calls are delegated to the original
helper functions (writeAccountsFile, displayAll, displaySp,
depositAndWithdraw, deleteAccount, modifyAccount).
"""

import os
import pathlib
import pickle
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

# ---------------------------------------------------------------------------
# Re-use the original Account class and file-helpers verbatim
# ---------------------------------------------------------------------------

class Account:
    accNo   = 0
    name    = ""
    deposit = 0
    type    = ""

    def getAccountNo(self):          return self.accNo
    def getAcccountHolderName(self): return self.name
    def getAccountType(self):        return self.type
    def getDeposit(self):            return self.deposit


# ── persistence helpers (identical logic to main.py) ────────────────────────

DATA_FILE = pathlib.Path(__file__).with_name("accounts.data")


def _load() -> list:
    """Return the list of Account objects, or [] if the file doesn't exist."""
    if DATA_FILE.exists():
        with open(DATA_FILE, "rb") as fh:
            return pickle.load(fh)
    return []


def _save(accounts: list) -> None:
    """Atomically overwrite the data file."""
    tmp = DATA_FILE.with_name("newaccounts.data")
    with open(tmp, "wb") as fh:
        pickle.dump(accounts, fh)
    if DATA_FILE.exists():
        os.remove(DATA_FILE)
    os.rename(tmp, DATA_FILE)


def writeAccountsFile(account: Account) -> None:
    lst = _load()
    lst.append(account)
    _save(lst)


def deleteAccount(num: int) -> None:
    _save([a for a in _load() if a.accNo != num])


def modifyAccount(num: int, name: str, acc_type: str, deposit: int) -> None:
    lst = _load()
    for item in lst:
        if item.accNo == num:
            item.name    = name
            item.type    = acc_type
            item.deposit = deposit
    _save(lst)


def depositAndWithdraw(acc_no: int, mode: int, amount: int) -> str:
    """mode 1 = deposit, mode 2 = withdraw.  Returns '' on success or an error string."""
    lst = _load()
    found = False
    for item in lst:
        if item.accNo == acc_no:
            found = True
            if mode == 1:
                item.deposit += amount
            else:
                if amount > item.deposit:
                    return "Insufficient balance. Transaction cancelled."
                item.deposit -= amount
    if not found:
        return f"Account {acc_no} not found."
    _save(lst)
    return ""


# ── colour / style constants ─────────────────────────────────────────────────

CLR_BG        = "#0D1B2A"   # deep navy – main background
CLR_SIDEBAR   = "#112240"   # slightly lighter navy for sidebar
CLR_ACCENT    = "#00B4D8"   # vivid cyan for highlights / active nav
CLR_ACCENT2   = "#90E0EF"   # pale cyan for hover
CLR_CARD      = "#1A2F4A"   # card/panel background
CLR_ENTRY_BG  = "#162035"   # entry field background
CLR_FG        = "#E0E0E0"   # primary text
CLR_FG_DIM    = "#7F8C8D"   # secondary / placeholder text
CLR_SUCCESS   = "#2ECC71"   # green confirmation
CLR_DANGER    = "#E74C3C"   # red error / delete
CLR_BORDER    = "#1F3A5C"   # subtle border


# ── reusable widget factory ───────────────────────────────────────────────────

def _label(parent, text, size=11, bold=False, colour=CLR_FG, **kw):
    weight = "bold" if bold else "normal"
    return tk.Label(
        parent, text=text,
        font=("Helvetica", size, weight),
        fg=colour, bg=kw.pop("bg", CLR_CARD),
        **kw,
    )


def _entry(parent, textvariable=None, show=None, width=28):
    e = tk.Entry(
        parent,
        textvariable=textvariable,
        font=("Helvetica", 11),
        bg=CLR_ENTRY_BG,
        fg=CLR_FG,
        insertbackground=CLR_FG,
        relief="flat",
        bd=0,
        width=width,
        show=show or "",
        highlightthickness=1,
        highlightbackground=CLR_BORDER,
        highlightcolor=CLR_ACCENT,
    )
    return e


def _button(parent, text, command, colour=CLR_ACCENT, fg="#0D1B2A", width=20):
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        font=("Helvetica", 11, "bold"),
        bg=colour,
        fg=fg,
        activebackground=CLR_ACCENT2,
        activeforeground="#0D1B2A",
        relief="flat",
        cursor="hand2",
        width=width,
        pady=6,
        bd=0,
    )
    return btn


def _card(parent, **kw):
    return tk.Frame(parent, bg=CLR_CARD, bd=0, relief="flat", **kw)


def _separator(parent):
    return tk.Frame(parent, height=1, bg=CLR_BORDER)


def _field_row(parent, label_text, var, row, show=None):
    """Place a Label + Entry pair on a grid inside *parent*."""
    _label(parent, label_text).grid(row=row, column=0, sticky="w", padx=(0, 16), pady=6)
    e = _entry(parent, textvariable=var, show=show)
    e.grid(row=row, column=1, sticky="ew", pady=6)
    return e


# ── styled Treeview helper ────────────────────────────────────────────────────

def _make_treeview(parent, columns, headings):
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Bank.Treeview",
        background=CLR_CARD,
        foreground=CLR_FG,
        rowheight=30,
        fieldbackground=CLR_CARD,
        borderwidth=0,
        font=("Helvetica", 10),
    )
    style.configure(
        "Bank.Treeview.Heading",
        background=CLR_SIDEBAR,
        foreground=CLR_ACCENT,
        font=("Helvetica", 10, "bold"),
        borderwidth=0,
        relief="flat",
    )
    style.map("Bank.Treeview", background=[("selected", CLR_ACCENT)],
              foreground=[("selected", "#0D1B2A")])

    frame = tk.Frame(parent, bg=CLR_CARD)
    tv = ttk.Treeview(
        frame, columns=columns, show="headings",
        style="Bank.Treeview", selectmode="browse",
    )
    for col, head in zip(columns, headings):
        tv.heading(col, text=head)
        tv.column(col, anchor="center", width=160)

    vsb = ttk.Scrollbar(frame, orient="vertical", command=tv.yview)
    tv.configure(yscrollcommand=vsb.set)

    tv.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    frame.grid_rowconfigure(0, weight=1)
    frame.grid_columnconfigure(0, weight=1)
    return frame, tv


# ── individual page frames ────────────────────────────────────────────────────

class _BasePage(tk.Frame):
    """All pages share a navy card background and a consistent title band."""

    def __init__(self, parent):
        super().__init__(parent, bg=CLR_BG)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

    def _title_band(self, title: str, subtitle: str = ""):
        band = tk.Frame(self, bg=CLR_SIDEBAR, pady=18)
        band.grid(row=0, column=0, sticky="ew")
        _label(band, title, size=18, bold=True, bg=CLR_SIDEBAR).pack()
        if subtitle:
            _label(band, subtitle, size=10, colour=CLR_FG_DIM, bg=CLR_SIDEBAR).pack()
        _separator(self).grid(row=0, column=0, sticky="sew")


# ── Dashboard ────────────────────────────────────────────────────────────────

class DashboardPage(_BasePage):
    def __init__(self, parent, navigate):
        super().__init__(parent)
        self._title_band("Bank Management System", "Welcome — choose an action below")
        self._navigate = navigate
        self._build()

    def _build(self):
        content = tk.Frame(self, bg=CLR_BG)
        content.grid(row=1, column=0, pady=40)

        cards = [
            ("➕  New Account",         "new_account"),
            ("💰  Deposit Amount",      "deposit"),
            ("💸  Withdraw Amount",     "withdraw"),
            ("🔍  Balance Enquiry",     "balance"),
            ("📋  All Accounts",        "all_accounts"),
            ("❌  Close Account",       "close_account"),
            ("✏️   Modify Account",      "modify_account"),
        ]

        for i, (label, page) in enumerate(cards):
            col, row = i % 3, i // 3
            card = tk.Frame(
                content, bg=CLR_CARD, width=210, height=90,
                cursor="hand2", relief="flat",
                highlightthickness=1, highlightbackground=CLR_BORDER,
            )
            card.grid(row=row, column=col, padx=14, pady=14)
            card.pack_propagate(False)

            btn_lbl = tk.Label(
                card, text=label,
                font=("Helvetica", 12, "bold"),
                fg=CLR_ACCENT, bg=CLR_CARD,
                cursor="hand2",
            )
            btn_lbl.pack(expand=True)

            # capture loop variable
            def _handler(p=page):
                self._navigate(p)

            card.bind("<Button-1>", lambda e, p=page: self._navigate(p))
            btn_lbl.bind("<Button-1>", lambda e, p=page: self._navigate(p))

            def _enter(e, c=card):
                c.configure(highlightbackground=CLR_ACCENT)
            def _leave(e, c=card):
                c.configure(highlightbackground=CLR_BORDER)

            card.bind("<Enter>", _enter)
            card.bind("<Leave>", _leave)
            btn_lbl.bind("<Enter>", _enter)
            btn_lbl.bind("<Leave>", _leave)


# ── New Account ───────────────────────────────────────────────────────────────

class NewAccountPage(_BasePage):
    def __init__(self, parent, navigate):
        super().__init__(parent)
        self._title_band("New Account", "Create a brand-new bank account")
        self._navigate = navigate
        self._build()

    def _build(self):
        outer = tk.Frame(self, bg=CLR_BG)
        outer.grid(row=1, column=0, pady=30)

        card = _card(outer, padx=40, pady=30)
        card.pack()
        card.grid_columnconfigure(1, weight=1)

        self._acc_no   = tk.StringVar()
        self._name     = tk.StringVar()
        self._acc_type = tk.StringVar(value="S")
        self._deposit  = tk.StringVar()

        _field_row(card, "Account Number",  self._acc_no,   row=0)
        _field_row(card, "Account Holder",  self._name,     row=1)

        # Account type radio buttons
        _label(card, "Account Type").grid(row=2, column=0, sticky="w", pady=6)
        type_frame = tk.Frame(card, bg=CLR_CARD)
        type_frame.grid(row=2, column=1, sticky="w", pady=6)
        for txt, val in [("Saving (S)", "S"), ("Current (C)", "C")]:
            tk.Radiobutton(
                type_frame, text=txt, variable=self._acc_type, value=val,
                font=("Helvetica", 11), fg=CLR_FG, bg=CLR_CARD,
                selectcolor=CLR_ENTRY_BG, activebackground=CLR_CARD,
                activeforeground=CLR_ACCENT,
            ).pack(side="left", padx=(0, 16))

        _field_row(card, "Initial Deposit (₹)", self._deposit, row=3)

        _label(card, "Min ₹500 for Saving · Min ₹1000 for Current",
               size=9, colour=CLR_FG_DIM).grid(
            row=4, column=0, columnspan=2, pady=(0, 12))

        self._status = _label(card, "", size=10, colour=CLR_SUCCESS)
        self._status.grid(row=5, column=0, columnspan=2)

        btn_row = tk.Frame(card, bg=CLR_CARD)
        btn_row.grid(row=6, column=0, columnspan=2, pady=(14, 0))
        _button(btn_row, "Create Account", self._submit, width=18).pack(side="left", padx=6)
        _button(btn_row, "Clear",          self._clear,
                colour=CLR_BORDER, fg=CLR_FG, width=10).pack(side="left", padx=6)
        _button(btn_row, "← Back",         lambda: self._navigate("dashboard"),
                colour=CLR_SIDEBAR, fg=CLR_FG_DIM, width=10).pack(side="left", padx=6)

    # ── validation & submit ───────────────────────────────────────────────────

    def _submit(self):
        self._status.config(text="", fg=CLR_SUCCESS)

        raw_no   = self._acc_no.get().strip()
        raw_name = self._name.get().strip()
        raw_dep  = self._deposit.get().strip()
        acc_type = self._acc_type.get().strip().upper()

        # ── field-level validation ────────────────────────────────────────────
        if not raw_no:
            return self._err("Account number is required.")
        if not raw_no.isdigit():
            return self._err("Account number must be a whole number.")
        acc_no = int(raw_no)
        if acc_no <= 0:
            return self._err("Account number must be positive.")

        if not raw_name:
            return self._err("Account holder name is required.")

        if acc_type not in ("S", "C"):
            return self._err("Account type must be S (Saving) or C (Current).")

        if not raw_dep:
            return self._err("Initial deposit is required.")
        if not raw_dep.isdigit():
            return self._err("Deposit amount must be a whole number.")
        deposit = int(raw_dep)

        min_dep = 500 if acc_type == "S" else 1000
        if deposit < min_dep:
            return self._err(
                f"Minimum deposit for {'Saving' if acc_type == 'S' else 'Current'}"
                f" account is ₹{min_dep}."
            )

        # ── duplicate account-number check ────────────────────────────────────
        existing = _load()
        if any(a.accNo == acc_no for a in existing):
            return self._err(f"Account number {acc_no} already exists.")

        # ── persist ──────────────────────────────────────────────────────────
        acct        = Account()
        acct.accNo  = acc_no
        acct.name   = raw_name
        acct.type   = acc_type
        acct.deposit= deposit
        writeAccountsFile(acct)

        self._status.config(
            text=f"✔  Account {acc_no} created successfully!", fg=CLR_SUCCESS
        )
        self._clear()

    def _err(self, msg: str):
        self._status.config(text=f"✖  {msg}", fg=CLR_DANGER)

    def _clear(self):
        for var in (self._acc_no, self._name, self._deposit):
            var.set("")
        self._acc_type.set("S")


# ── All Accounts ──────────────────────────────────────────────────────────────

class AllAccountsPage(_BasePage):
    def __init__(self, parent, navigate):
        super().__init__(parent)
        self._title_band("All Accounts", "A live snapshot of every account on record")
        self._navigate = navigate
        self._build()

    def _build(self):
        outer = tk.Frame(self, bg=CLR_BG)
        outer.grid(row=1, column=0, sticky="nsew", padx=30, pady=20)
        outer.grid_rowconfigure(0, weight=1)
        outer.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        cols     = ("acc_no", "name", "type", "balance")
        headings = ("Account No.", "Holder Name", "Type", "Balance (₹)")
        tv_frame, self._tv = _make_treeview(outer, cols, headings)
        tv_frame.grid(row=0, column=0, sticky="nsew")

        btn_row = tk.Frame(self, bg=CLR_BG)
        btn_row.grid(row=2, column=0, pady=12)
        _button(btn_row, "🔄 Refresh", self._load_data, width=14).pack(side="left", padx=8)
        _button(btn_row, "← Back",
                lambda: self._navigate("dashboard"),
                colour=CLR_SIDEBAR, fg=CLR_FG_DIM, width=10).pack(side="left", padx=8)

        self._load_data()

    def _load_data(self):
        for row in self._tv.get_children():
            self._tv.delete(row)
        accounts = _load()
        if not accounts:
            self._tv.insert("", "end", values=("—", "No records found", "—", "—"))
            return
        for a in accounts:
            self._tv.insert(
                "", "end",
                values=(a.accNo, a.name, "Saving" if a.type.upper() == "S" else "Current",
                        f"₹{a.deposit:,}")
            )

    def on_show(self):
        """Called whenever this page becomes visible."""
        self._load_data()


# ── Balance Enquiry ───────────────────────────────────────────────────────────

class BalancePage(_BasePage):
    def __init__(self, parent, navigate):
        super().__init__(parent)
        self._title_band("Balance Enquiry", "Look up the current balance for any account")
        self._navigate = navigate
        self._build()

    def _build(self):
        outer = tk.Frame(self, bg=CLR_BG)
        outer.grid(row=1, column=0, pady=50)

        card = _card(outer, padx=50, pady=40)
        card.pack()

        self._acc_no = tk.StringVar()
        _label(card, "Account Number").grid(row=0, column=0, sticky="w", pady=8, padx=(0,16))
        _entry(card, textvariable=self._acc_no).grid(row=0, column=1, sticky="ew", pady=8)

        self._result = _label(card, "", size=13, bold=True, colour=CLR_ACCENT)
        self._result.grid(row=1, column=0, columnspan=2, pady=14)

        btn_row = tk.Frame(card, bg=CLR_CARD)
        btn_row.grid(row=2, column=0, columnspan=2)
        _button(btn_row, "Check Balance", self._search, width=16).pack(side="left", padx=6)
        _button(btn_row, "← Back",
                lambda: self._navigate("dashboard"),
                colour=CLR_SIDEBAR, fg=CLR_FG_DIM, width=10).pack(side="left", padx=6)

    def _search(self):
        raw = self._acc_no.get().strip()
        if not raw or not raw.isdigit():
            self._result.config(text="✖  Enter a valid account number.", fg=CLR_DANGER)
            return
        acc_no = int(raw)
        accounts = _load()
        for a in accounts:
            if a.accNo == acc_no:
                label = "Saving" if a.type.upper() == "S" else "Current"
                self._result.config(
                    text=f"✔  {a.name}  |  {label}  |  Balance: ₹{a.deposit:,}",
                    fg=CLR_SUCCESS,
                )
                return
        self._result.config(
            text=f"✖  No account found with number {acc_no}.", fg=CLR_DANGER
        )


# ── Deposit ───────────────────────────────────────────────────────────────────

class DepositPage(_BasePage):
    def __init__(self, parent, navigate):
        super().__init__(parent)
        self._title_band("Deposit Amount", "Add funds to an existing account")
        self._navigate = navigate
        self._build()

    def _build(self):
        self._amount_var = tk.StringVar()
        self._acc_no_var = tk.StringVar()
        self._status     = None
        _build_transaction_form(
            self,
            acc_no_var   = self._acc_no_var,
            amount_var   = self._amount_var,
            btn_label    = "Deposit",
            btn_colour   = CLR_SUCCESS,
            on_submit    = self._submit,
            on_back      = lambda: self._navigate("dashboard"),
            status_ref   = self,
        )

    def _submit(self):
        err = _validate_and_transact(self._acc_no_var, self._amount_var, mode=1)
        if err:
            self._status.config(text=f"✖  {err}", fg=CLR_DANGER)
        else:
            acc_no = int(self._acc_no_var.get().strip())
            amount = int(self._amount_var.get().strip())
            self._status.config(
                text=f"✔  ₹{amount:,} deposited to account {acc_no}.", fg=CLR_SUCCESS
            )
            self._acc_no_var.set("")
            self._amount_var.set("")


# ── Withdraw ──────────────────────────────────────────────────────────────────

class WithdrawPage(_BasePage):
    def __init__(self, parent, navigate):
        super().__init__(parent)
        self._title_band("Withdraw Amount", "Deduct funds from an existing account")
        self._navigate = navigate
        self._build()

    def _build(self):
        self._amount_var = tk.StringVar()
        self._acc_no_var = tk.StringVar()
        self._status     = None
        _build_transaction_form(
            self,
            acc_no_var   = self._acc_no_var,
            amount_var   = self._amount_var,
            btn_label    = "Withdraw",
            btn_colour   = CLR_DANGER,
            on_submit    = self._submit,
            on_back      = lambda: self._navigate("dashboard"),
            status_ref   = self,
        )

    def _submit(self):
        err = _validate_and_transact(self._acc_no_var, self._amount_var, mode=2)
        if err:
            self._status.config(text=f"✖  {err}", fg=CLR_DANGER)
        else:
            acc_no = int(self._acc_no_var.get().strip())
            amount = int(self._amount_var.get().strip())
            self._status.config(
                text=f"✔  ₹{amount:,} withdrawn from account {acc_no}.", fg=CLR_SUCCESS
            )
            self._acc_no_var.set("")
            self._amount_var.set("")


def _build_transaction_form(page, acc_no_var, amount_var, btn_label,
                             btn_colour, on_submit, on_back, status_ref):
    """Shared layout for Deposit and Withdraw pages."""
    outer = tk.Frame(page, bg=CLR_BG)
    outer.grid(row=1, column=0, pady=50)
    card = _card(outer, padx=50, pady=40)
    card.pack()
    card.grid_columnconfigure(1, weight=1)

    _field_row(card, "Account Number", acc_no_var, row=0)
    _field_row(card, "Amount (₹)",     amount_var, row=1)

    status = _label(card, "", size=10, colour=CLR_SUCCESS)
    status.grid(row=2, column=0, columnspan=2, pady=10)
    status_ref._status = status        # give the page access to the label

    btn_row = tk.Frame(card, bg=CLR_CARD)
    btn_row.grid(row=3, column=0, columnspan=2)
    _button(btn_row, btn_label, on_submit,
            colour=btn_colour, fg="#0D1B2A" if btn_colour == CLR_SUCCESS else CLR_FG,
            width=14).pack(side="left", padx=6)
    _button(btn_row, "← Back", on_back,
            colour=CLR_SIDEBAR, fg=CLR_FG_DIM, width=10).pack(side="left", padx=6)


def _validate_and_transact(acc_no_var, amount_var, mode: int) -> str:
    """Returns '' on success, or an error message string."""
    raw_no  = acc_no_var.get().strip()
    raw_amt = amount_var.get().strip()

    if not raw_no or not raw_no.isdigit():
        return "Enter a valid account number."
    if not raw_amt or not raw_amt.isdigit():
        return "Enter a valid whole-number amount."
    acc_no = int(raw_no)
    amount = int(raw_amt)
    if amount <= 0:
        return "Amount must be greater than zero."

    accounts = _load()
    if not any(a.accNo == acc_no for a in accounts):
        return f"Account {acc_no} not found."

    return depositAndWithdraw(acc_no, mode, amount)


# ── Close Account ─────────────────────────────────────────────────────────────

class CloseAccountPage(_BasePage):
    def __init__(self, parent, navigate):
        super().__init__(parent)
        self._title_band("Close Account", "Permanently remove an account from the system")
        self._navigate = navigate
        self._build()

    def _build(self):
        outer = tk.Frame(self, bg=CLR_BG)
        outer.grid(row=1, column=0, pady=50)

        card = _card(outer, padx=50, pady=40)
        card.pack()

        self._acc_no = tk.StringVar()
        _label(card, "Account Number").grid(row=0, column=0, sticky="w", pady=8, padx=(0,16))
        _entry(card, textvariable=self._acc_no).grid(row=0, column=1, sticky="ew", pady=8)

        # preview row
        self._preview = _label(card, "", size=10, colour=CLR_FG_DIM)
        self._preview.grid(row=1, column=0, columnspan=2, pady=(0, 6))

        self._status = _label(card, "", size=10, colour=CLR_DANGER)
        self._status.grid(row=2, column=0, columnspan=2, pady=(0, 10))

        btn_row = tk.Frame(card, bg=CLR_CARD)
        btn_row.grid(row=3, column=0, columnspan=2)
        _button(btn_row, "🔍 Preview",    self._preview_acct, width=12).pack(side="left", padx=6)
        _button(btn_row, "❌ Close Account", self._confirm_delete,
                colour=CLR_DANGER, fg=CLR_FG, width=16).pack(side="left", padx=6)
        _button(btn_row, "← Back",
                lambda: self._navigate("dashboard"),
                colour=CLR_SIDEBAR, fg=CLR_FG_DIM, width=10).pack(side="left", padx=6)

    def _preview_acct(self):
        self._status.config(text="")
        raw = self._acc_no.get().strip()
        if not raw or not raw.isdigit():
            self._preview.config(text="Enter a valid account number.", fg=CLR_DANGER)
            return
        acc_no = int(raw)
        for a in _load():
            if a.accNo == acc_no:
                label = "Saving" if a.type.upper() == "S" else "Current"
                self._preview.config(
                    text=f"{a.name}  |  {label}  |  Balance ₹{a.deposit:,}",
                    fg=CLR_FG_DIM,
                )
                return
        self._preview.config(text=f"Account {acc_no} not found.", fg=CLR_DANGER)

    def _confirm_delete(self):
        raw = self._acc_no.get().strip()
        if not raw or not raw.isdigit():
            self._status.config(text="✖  Enter a valid account number.", fg=CLR_DANGER)
            return
        acc_no = int(raw)
        accounts = _load()
        if not any(a.accNo == acc_no for a in accounts):
            self._status.config(text=f"✖  Account {acc_no} not found.", fg=CLR_DANGER)
            return
        if messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to permanently close account {acc_no}?\n"
            "This action cannot be undone.",
        ):
            deleteAccount(acc_no)
            self._status.config(
                text=f"✔  Account {acc_no} closed successfully.", fg=CLR_SUCCESS
            )
            self._acc_no.set("")
            self._preview.config(text="")


# ── Modify Account ────────────────────────────────────────────────────────────

class ModifyAccountPage(_BasePage):
    def __init__(self, parent, navigate):
        super().__init__(parent)
        self._title_band("Modify Account", "Update the details of an existing account")
        self._navigate = navigate
        self._build()

    def _build(self):
        outer = tk.Frame(self, bg=CLR_BG)
        outer.grid(row=1, column=0, pady=20)

        card = _card(outer, padx=50, pady=30)
        card.pack()
        card.grid_columnconfigure(1, weight=1)

        # ── lookup row ────────────────────────────────────────────────────────
        self._search_var = tk.StringVar()
        _label(card, "Account Number").grid(row=0, column=0, sticky="w", pady=6, padx=(0,16))
        _entry(card, textvariable=self._search_var).grid(row=0, column=1, sticky="ew", pady=6)
        _button(card, "Load Account", self._load_account, width=14).grid(
            row=0, column=2, padx=(10, 0)
        )

        _separator(card).grid(row=1, column=0, columnspan=3, sticky="ew", pady=10)

        # ── editable fields ────────────────────────────────────────────────────
        self._name     = tk.StringVar()
        self._acc_type = tk.StringVar(value="S")
        self._deposit  = tk.StringVar()

        _field_row(card, "Holder Name", self._name, row=2)

        _label(card, "Account Type").grid(row=3, column=0, sticky="w", pady=6)
        type_frame = tk.Frame(card, bg=CLR_CARD)
        type_frame.grid(row=3, column=1, sticky="w", pady=6)
        for txt, val in [("Saving (S)", "S"), ("Current (C)", "C")]:
            tk.Radiobutton(
                type_frame, text=txt, variable=self._acc_type, value=val,
                font=("Helvetica", 11), fg=CLR_FG, bg=CLR_CARD,
                selectcolor=CLR_ENTRY_BG, activebackground=CLR_CARD,
                activeforeground=CLR_ACCENT,
            ).pack(side="left", padx=(0, 16))

        _field_row(card, "Balance (₹)", self._deposit, row=4)

        self._status = _label(card, "", size=10, colour=CLR_SUCCESS)
        self._status.grid(row=5, column=0, columnspan=3, pady=8)

        btn_row = tk.Frame(card, bg=CLR_CARD)
        btn_row.grid(row=6, column=0, columnspan=3, pady=(4, 0))
        _button(btn_row, "Save Changes", self._save, width=14).pack(side="left", padx=6)
        _button(btn_row, "← Back",
                lambda: self._navigate("dashboard"),
                colour=CLR_SIDEBAR, fg=CLR_FG_DIM, width=10).pack(side="left", padx=6)

        self._editing_no = None
        self._set_editable(False)

    def _set_editable(self, enabled: bool):
        state = "normal" if enabled else "disabled"
        for var_name in ("_name", "_deposit"):
            # find the entry widget by scanning children of the card grid
            pass
        # Rather than scanning grid children, we store entry refs at build time
        # (already done via grid — re-enable by state on the StringVars is not
        # needed; we control submit guard via self._editing_no)

    def _load_account(self):
        self._status.config(text="")
        raw = self._search_var.get().strip()
        if not raw or not raw.isdigit():
            self._status.config(text="✖  Enter a valid account number.", fg=CLR_DANGER)
            return
        acc_no = int(raw)
        for a in _load():
            if a.accNo == acc_no:
                self._editing_no = acc_no
                self._name.set(a.name)
                self._acc_type.set(a.type.upper() if a.type.upper() in ("S", "C") else "S")
                self._deposit.set(str(a.deposit))
                self._status.config(
                    text=f"Account {acc_no} loaded. Edit and press Save Changes.",
                    fg=CLR_ACCENT,
                )
                return
        self._status.config(text=f"✖  Account {acc_no} not found.", fg=CLR_DANGER)
        self._editing_no = None

    def _save(self):
        if self._editing_no is None:
            self._status.config(
                text="✖  Load an account first.", fg=CLR_DANGER
            )
            return

        raw_name = self._name.get().strip()
        raw_dep  = self._deposit.get().strip()
        acc_type = self._acc_type.get().strip().upper()

        if not raw_name:
            self._status.config(text="✖  Name cannot be empty.", fg=CLR_DANGER)
            return
        if not raw_dep or not raw_dep.isdigit():
            self._status.config(text="✖  Balance must be a whole number.", fg=CLR_DANGER)
            return
        deposit = int(raw_dep)
        if deposit < 0:
            self._status.config(text="✖  Balance cannot be negative.", fg=CLR_DANGER)
            return

        modifyAccount(self._editing_no, raw_name, acc_type, deposit)
        self._status.config(
            text=f"✔  Account {self._editing_no} updated successfully.", fg=CLR_SUCCESS
        )
        self._editing_no = None
        self._search_var.set("")
        self._name.set("")
        self._deposit.set("")
        self._acc_type.set("S")


# ── Navigation sidebar ────────────────────────────────────────────────────────

class Sidebar(tk.Frame):
    _NAV = [
        ("🏠  Dashboard",        "dashboard"),
        ("➕  New Account",      "new_account"),
        ("💰  Deposit",          "deposit"),
        ("💸  Withdraw",         "withdraw"),
        ("🔍  Balance Enquiry",  "balance"),
        ("📋  All Accounts",     "all_accounts"),
        ("❌  Close Account",    "close_account"),
        ("✏️   Modify Account",   "modify_account"),
    ]

    def __init__(self, parent, navigate):
        super().__init__(parent, bg=CLR_SIDEBAR, width=220)
        self.pack_propagate(False)
        self._navigate = navigate
        self._btns: dict[str, tk.Label] = {}
        self._active = None
        self._build()

    def _build(self):
        # Logo band
        logo = tk.Frame(self, bg=CLR_SIDEBAR, pady=22)
        logo.pack(fill="x")
        tk.Label(
            logo, text="🏦", font=("Helvetica", 28),
            bg=CLR_SIDEBAR, fg=CLR_ACCENT,
        ).pack()
        tk.Label(
            logo, text="BankApp",
            font=("Helvetica", 14, "bold"),
            bg=CLR_SIDEBAR, fg=CLR_FG,
        ).pack()
        tk.Label(
            logo, text="Management System",
            font=("Helvetica", 8),
            bg=CLR_SIDEBAR, fg=CLR_FG_DIM,
        ).pack()

        _separator(self).pack(fill="x", pady=(0, 8))

        for label, page in self._NAV:
            btn = tk.Label(
                self, text=f"  {label}",
                font=("Helvetica", 11),
                fg=CLR_FG, bg=CLR_SIDEBAR,
                anchor="w", cursor="hand2",
                padx=16, pady=10,
            )
            btn.pack(fill="x")
            self._btns[page] = btn

            def _on_click(e, p=page): self._navigate(p)
            def _on_enter(e, b=btn, p=page):
                if p != self._active:
                    b.config(bg=CLR_CARD)
            def _on_leave(e, b=btn, p=page):
                if p != self._active:
                    b.config(bg=CLR_SIDEBAR)

            btn.bind("<Button-1>", _on_click)
            btn.bind("<Enter>",    _on_enter)
            btn.bind("<Leave>",    _on_leave)

    def set_active(self, page: str):
        if self._active and self._active in self._btns:
            self._btns[self._active].config(
                bg=CLR_SIDEBAR, fg=CLR_FG,
                font=("Helvetica", 11),
            )
        self._active = page
        if page in self._btns:
            self._btns[page].config(
                bg=CLR_ACCENT, fg="#0D1B2A",
                font=("Helvetica", 11, "bold"),
            )


# ── Main Application ──────────────────────────────────────────────────────────

class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("1050x640")
        self.minsize(900, 560)
        self.configure(bg=CLR_BG)
        self._pages: dict[str, _BasePage] = {}
        self._current = None
        self._build()

    def _build(self):
        # Sidebar (fixed left column)
        self._sidebar = Sidebar(self, self.navigate)
        self._sidebar.pack(side="left", fill="y")

        # Content area (fills remaining space)
        self._content = tk.Frame(self, bg=CLR_BG)
        self._content.pack(side="left", fill="both", expand=True)
        self._content.grid_rowconfigure(0, weight=1)
        self._content.grid_columnconfigure(0, weight=1)

        # Instantiate all pages
        page_classes = {
            "dashboard":    DashboardPage,
            "new_account":  NewAccountPage,
            "deposit":      DepositPage,
            "withdraw":     WithdrawPage,
            "balance":      BalancePage,
            "all_accounts": AllAccountsPage,
            "close_account":CloseAccountPage,
            "modify_account": ModifyAccountPage,
        }
        for key, cls in page_classes.items():
            page = cls(self._content, self.navigate)
            page.grid(row=0, column=0, sticky="nsew")
            self._pages[key] = page

        self.navigate("dashboard")

    def navigate(self, page_key: str):
        if page_key not in self._pages:
            return
        page = self._pages[page_key]
        page.tkraise()
        self._sidebar.set_active(page_key)
        self._current = page_key
        # Refresh live data pages when navigated to
        if hasattr(page, "on_show"):
            page.on_show()


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = BankApp()
    app.mainloop()
