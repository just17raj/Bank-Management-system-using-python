import customtkinter as ctk
from tkinter import messagebox
from decimal import Decimal

from bank_backend import BankManager


# ==========================================================
# YOURBANK - DIGITAL BANKING APPLICATION
# GUI: CustomTkinter | Backend: bank_backend.py
# ==========================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

# Design System: Deep forest + clean ivory + emerald + muted gold
FONT_FAMILY = "Segoe UI"

BG = "#F3F6F4"
SIDEBAR = "#173B35"
SIDEBAR_HOVER = "#244F46"
SIDEBAR_ACTIVE = "#2B5B4F"
SIDEBAR_FOOTER = "#20483F"

CARD = "#FFFFFF"
BORDER = "#DCE5E0"
TEXT_PRIMARY = "#202B27"
TEXT_MUTED = "#6B7A72"
TEXT_ON_DARK = "#EAF2EE"
TEXT_SUB_DARK = "#B8CDC4"

GOLD = "#D9B66F"
GREEN = "#16845B"
GREEN_HOVER = "#12634F"
GREEN_SOFT = "#E6F3ED"
RED = "#C94C4C"
RED_SOFT = "#FDECEC"
SLATE_BTN = "#E7EFEB"


class YourBankApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("YOURBANK | Digital Banking")
        self.geometry("1200x760")
        self.minsize(1000, 660)
        self.configure(fg_color=BG)

        # Existing backend connection
        self.bank = BankManager()
        self.current_account = None
        self.current_section = "Overview"
        self.toast_widget = None
        self.toast_job = None

        # References for live header/sidebar updates
        self.sidebar_name_label = None
        self.topbar_name_label = None

        self.create_login_screen()

    # ======================================================
    # COMMON UI HELPERS
    # ======================================================

    def clear_window(self):
        if self.toast_job:
            self.after_cancel(self.toast_job)
            self.toast_job = None
        self.toast_widget = None
        for widget in self.winfo_children():
            widget.destroy()

    def make_label(self, parent, text, size=13, color=TEXT_PRIMARY,
                   weight="normal", **kwargs):
        return ctk.CTkLabel(
            parent,
            text=text,
            font=(FONT_FAMILY, size, weight),
            text_color=color,
            **kwargs
        )

    def make_entry(self, parent, placeholder, show=None, width=None):
        kwargs = {}
        if width is not None:
            kwargs["width"] = width
        return ctk.CTkEntry(
            parent,
            height=44,
            placeholder_text=placeholder,
            show=show if show else "",
            corner_radius=9,
            fg_color=CARD,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT_PRIMARY,
            placeholder_text_color="#8A9891",
            font=(FONT_FAMILY, 13),
            **kwargs
        )

    def make_password_field(self, parent, placeholder):
        """Creates a password entry row with a Show/Hide toggle button."""
        wrapper = ctk.CTkFrame(parent, fg_color="transparent")
        entry = self.make_entry(wrapper, placeholder, show="•")
        entry.pack(side="left", fill="x", expand=True)

        state = {"visible": False}

        def toggle():
            state["visible"] = not state["visible"]
            entry.configure(show="" if state["visible"] else "•")
            btn.configure(text="Hide" if state["visible"] else "Show")

        btn = ctk.CTkButton(
            wrapper,
            text="Show",
            width=60,
            height=44,
            corner_radius=9,
            fg_color=SLATE_BTN,
            hover_color="#D8E5DF",
            text_color=SIDEBAR,
            font=(FONT_FAMILY, 12, "bold"),
            command=toggle
        )
        btn.pack(side="left", padx=(8, 0))
        return wrapper, entry

    def make_button(self, parent, text, command, primary=True, width=220, height=44):
        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=9,
            fg_color=GREEN if primary else "transparent",
            hover_color=GREEN_HOVER if primary else SLATE_BTN,
            border_width=0 if primary else 1,
            border_color=BORDER,
            text_color="#FFFFFF" if primary else SIDEBAR,
            font=(FONT_FAMILY, 13, "bold")
        )

    def show_message(self, label, text, success=False):
        label.configure(
            text=text,
            text_color=GREEN if success else RED
        )

    def show_toast(self, text, success=True, duration=3200):
        """Non-blocking in-app notification banner at bottom-right."""
        if self.toast_job:
            self.after_cancel(self.toast_job)
            self.toast_job = None
        if self.toast_widget and self.toast_widget.winfo_exists():
            self.toast_widget.destroy()

        bg_color = SIDEBAR if success else RED
        prefix = "✓  " if success else "⚠  "

        toast = ctk.CTkFrame(
            self, fg_color=bg_color, corner_radius=10,
            border_width=1, border_color=GOLD if success else RED
        )
        self.make_label(
            toast, f"{prefix}{text}", 12, "#FFFFFF", "bold",
            wraplength=360, justify="left"
        ).pack(padx=18, pady=12)

        toast.place(relx=0.97, rely=0.95, anchor="se")
        toast.lift()
        self.toast_widget = toast

        def dismiss():
            if toast.winfo_exists():
                toast.destroy()
            self.toast_job = None

        self.toast_job = self.after(duration, dismiss)

    def copy_to_clipboard(self, value, label="Copied to clipboard"):
        self.clipboard_clear()
        self.clipboard_append(str(value))
        self.update()
        self.show_toast(label, success=True, duration=2000)

    def _is_credit(self, tx_type: str) -> bool:
        t = str(tx_type).lower()
        return any(word in t for word in ("deposit", "credit", "received", "incoming"))

    # ======================================================
    # LOGIN SCREEN
    # ======================================================

    def create_login_screen(self):
        self.clear_window()

        main = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        main.pack(fill="both", expand=True)

        # Left Brand Panel
        left = ctk.CTkFrame(
            main, fg_color=SIDEBAR, corner_radius=0, width=460
        )
        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        self.make_label(
            left, "◆  YOURBANK", 26, GOLD, "bold"
        ).pack(anchor="w", padx=48, pady=(52, 95))

        self.make_label(
            left, "Banking made\nsimple & secure.", 38, "#FFFFFF", "bold",
            justify="left"
        ).pack(anchor="w", padx=48)

        self.make_label(
            left,
            "Your money. Your control.\nTrack balances, transfer funds, and review\nevery transaction from one clean workspace.",
            14, TEXT_SUB_DARK, justify="left"
        ).pack(anchor="w", padx=48, pady=22)

        self.make_label(
            left, "SECURE BANKING  •  ENCRYPTED ACCESS",
            10, GOLD, "bold"
        ).pack(side="bottom", anchor="w", padx=48, pady=40)

        # Right Auth Form
        right = ctk.CTkFrame(main, fg_color=BG, corner_radius=0)
        right.pack(side="right", fill="both", expand=True)

        card = ctk.CTkFrame(
            right, fg_color=CARD, corner_radius=18,
            border_width=1, border_color=BORDER, width=420
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=36, pady=36)

        self.make_label(inner, "Welcome Back", 28, TEXT_PRIMARY, "bold").pack(anchor="w")
        self.make_label(
            inner, "Sign in to access your digital account.", 13, TEXT_MUTED
        ).pack(anchor="w", pady=(4, 26))

        self.make_label(inner, "ACCOUNT NUMBER", 11, TEXT_PRIMARY, "bold").pack(
            anchor="w", pady=(0, 6)
        )
        self.account_entry = self.make_entry(inner, "Enter account number", width=348)
        self.account_entry.pack(fill="x", pady=(0, 18))

        self.make_label(inner, "PASSWORD", 11, TEXT_PRIMARY, "bold").pack(
            anchor="w", pady=(0, 6)
        )
        pw_wrapper, self.password_entry = self.make_password_field(
            inner, "Enter your password"
        )
        pw_wrapper.pack(fill="x", pady=(0, 8))

        self.login_message = self.make_label(inner, "", 12, RED, wraplength=340, justify="left")
        self.login_message.pack(anchor="w", pady=(4, 8))

        self.make_button(
            inner, "LOGIN TO ACCOUNT  →", self.login, True, 348
        ).pack(fill="x", pady=(6, 10))

        self.make_button(
            inner, "Create New Account", self.create_account_screen, False, 348
        ).pack(fill="x")

        self.make_label(
            inner, "© 2026 YOURBANK. All rights reserved.", 11, TEXT_MUTED
        ).pack(pady=(24, 0))

        # Keyboard convenience
        self.account_entry.focus()
        self.account_entry.bind("<Return>", lambda _e: self.password_entry.focus())
        self.password_entry.bind("<Return>", lambda _e: self.login())

    def login(self):
        account_number = self.account_entry.get().strip()
        password = self.password_entry.get()

        if not account_number or not password:
            self.show_message(
                self.login_message,
                "Please enter both your account number and password."
            )
            return

        success, message, account = self.bank.authenticate(
            account_number, password
        )

        if success:
            self.current_account = account
            self.create_dashboard()
        else:
            self.show_message(self.login_message, message)

    # ======================================================
    # CREATE ACCOUNT SCREEN
    # ======================================================

    def create_account_screen(self):
        self.clear_window()

        page = ctk.CTkFrame(self, fg_color=BG)
        page.pack(fill="both", expand=True)

        card = ctk.CTkFrame(
            page, fg_color=CARD, corner_radius=18,
            border_width=1, border_color=BORDER, width=460
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=36, pady=32)

        self.make_label(
            inner, "◆  YOURBANK", 20, GOLD, "bold"
        ).pack(anchor="w")

        self.make_label(
            inner, "Create Your Account", 26, TEXT_PRIMARY, "bold"
        ).pack(anchor="w", pady=(12, 2))

        self.make_label(
            inner, "Enter your details to open a new account.", 13, TEXT_MUTED
        ).pack(anchor="w", pady=(0, 20))

        self.make_label(inner, "FULL NAME", 11, TEXT_PRIMARY, "bold").pack(anchor="w", pady=(0, 5))
        self.name_entry = self.make_entry(inner, "Customer full name", width=388)
        self.name_entry.pack(fill="x", pady=(0, 12))

        self.make_label(inner, "PASSWORD", 11, TEXT_PRIMARY, "bold").pack(anchor="w", pady=(0, 5))
        pw_wrap, self.new_password_entry = self.make_password_field(
            inner, "Minimum 8 characters"
        )
        pw_wrap.pack(fill="x", pady=(0, 12))

        self.make_label(inner, "CONFIRM PASSWORD", 11, TEXT_PRIMARY, "bold").pack(anchor="w", pady=(0, 5))
        self.confirm_password_entry = self.make_entry(
            inner, "Re-enter password", show="•", width=388
        )
        self.confirm_password_entry.pack(fill="x", pady=(0, 12))

        self.make_label(inner, "INITIAL DEPOSIT (MIN ₹500)", 11, TEXT_PRIMARY, "bold").pack(anchor="w", pady=(0, 5))
        self.initial_deposit_entry = self.make_entry(
            inner, "e.g., 1000", width=388
        )
        self.initial_deposit_entry.pack(fill="x", pady=(0, 8))

        self.registration_message = self.make_label(
            inner, "", 12, RED, wraplength=380, justify="left"
        )
        self.registration_message.pack(anchor="w", pady=(2, 8))

        self.make_button(
            inner, "CREATE ACCOUNT", self.register_account, True, 388
        ).pack(fill="x", pady=(4, 10))

        self.make_button(
            inner, "Back to Login", self.create_login_screen, False, 388
        ).pack(fill="x")

        self.name_entry.focus()
        self.initial_deposit_entry.bind("<Return>", lambda _e: self.register_account())

    def register_account(self):
        name = self.name_entry.get().strip()
        password = self.new_password_entry.get()
        confirm = self.confirm_password_entry.get()
        initial_deposit = self.initial_deposit_entry.get().strip()

        if not name or not password or not confirm or not initial_deposit:
            self.show_message(
                self.registration_message, "Please fill in all fields."
            )
            return

        if password != confirm:
            self.show_message(
                self.registration_message, "Passwords do not match."
            )
            return

        success, message, account_number = self.bank.create_account_gui(
            name, password, initial_deposit
        )

        if success:
            messagebox.showinfo(
                "Account Created",
                f"{message}\n\nYour account number is:\n{account_number}\n\n"
                "Please save this number for login."
            )
            self.create_login_screen()
            self.account_entry.insert(0, account_number)
            self.password_entry.focus()
        else:
            self.show_message(self.registration_message, message)

    # ======================================================
    # DASHBOARD SHELL + SIDEBAR
    # ======================================================

    def create_dashboard(self):
        self.clear_window()

        self.dashboard_frame = ctk.CTkFrame(
            self, fg_color=BG, corner_radius=0
        )
        self.dashboard_frame.pack(fill="both", expand=True)

        # Fixed left sidebar
        self.sidebar = ctk.CTkFrame(
            self.dashboard_frame, fg_color=SIDEBAR,
            width=248, corner_radius=0
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(26, 26))
        self.make_label(
            brand, "◆  YOURBANK", 21, "#FFFFFF", "bold"
        ).pack(anchor="w")
        self.make_label(
            brand, "DIGITAL BANKING", 9, GOLD, "bold"
        ).pack(anchor="w", padx=(24, 0), pady=(2, 0))

        self.make_label(
            self.sidebar, "MAIN MENU", 10, "#9FB8AD", "bold"
        ).pack(anchor="w", padx=22, pady=(2, 10))

        menu = [
            ("Overview", "⌂"),
            ("Deposit Money", "＋"),
            ("Withdraw Money", "−"),
            ("Transfer Money", "⇄"),
            ("Transactions", "▤"),
            ("My Profile", "◉")
        ]
        self.nav_buttons = {}
        for name, symbol in menu:
            button = ctk.CTkButton(
                self.sidebar,
                text=f"  {symbol}    {name}",
                anchor="w", height=44, corner_radius=9,
                fg_color="transparent", hover_color=SIDEBAR_HOVER,
                text_color=TEXT_ON_DARK, font=(FONT_FAMILY, 13),
                command=lambda section=name: self.show_section(section)
            )
            button.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[name] = button

        # Pinned footer with signed-in customer & Logout
        footer = ctk.CTkFrame(
            self.sidebar, fg_color=SIDEBAR_FOOTER, corner_radius=12
        )
        footer.pack(side="bottom", fill="x", padx=12, pady=16)
        self.make_label(
            footer, "SIGNED IN AS", 9, TEXT_SUB_DARK, "bold"
        ).pack(anchor="w", padx=14, pady=(12, 2))
        self.sidebar_name_label = self.make_label(
            footer, self.current_account.customer_name, 13,
            "#FFFFFF", "bold", wraplength=192, justify="left"
        )
        self.sidebar_name_label.pack(anchor="w", padx=14, pady=(0, 10))

        ctk.CTkButton(
            footer, text="↪   Log out", command=self.logout,
            height=38, corner_radius=8, fg_color="#FFFFFF",
            hover_color="#E5EEE9", text_color=SIDEBAR,
            font=(FONT_FAMILY, 12, "bold")
        ).pack(fill="x", padx=10, pady=(0, 10))

        # Main workspace
        self.main_area = ctk.CTkFrame(
            self.dashboard_frame, fg_color=BG, corner_radius=0
        )
        self.main_area.pack(side="right", fill="both", expand=True)

        # Top header bar
        topbar = ctk.CTkFrame(
            self.main_area, fg_color=CARD, height=64,
            corner_radius=0, border_width=1, border_color=BORDER
        )
        topbar.pack(side="top", fill="x")
        topbar.pack_propagate(False)

        self.topbar_title = self.make_label(
            topbar, "Overview", 16, TEXT_PRIMARY, "bold"
        )
        self.topbar_title.pack(side="left", padx=36)

        self.topbar_name_label = self.make_label(
            topbar, f"{self.current_account.customer_name}  •  A/C {self.current_account.account_number}",
            12, TEXT_MUTED
        )
        self.topbar_name_label.pack(side="right", padx=36)

        # Single scrollable content area (never nest another scrollable frame inside)
        self.content = ctk.CTkScrollableFrame(
            self.main_area, fg_color=BG, corner_radius=0,
            scrollbar_button_color="#B7C9C0",
            scrollbar_button_hover_color=GREEN
        )
        self.content.pack(fill="both", expand=True)

        self.show_section("Overview")

    def refresh_identity_labels(self):
        """Syncs sidebar footer and top bar after customer name updates."""
        if self.sidebar_name_label and self.sidebar_name_label.winfo_exists():
            self.sidebar_name_label.configure(text=self.current_account.customer_name)
        if self.topbar_name_label and self.topbar_name_label.winfo_exists():
            self.topbar_name_label.configure(
                text=f"{self.current_account.customer_name}  •  A/C {self.current_account.account_number}"
            )

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def page_heading(self, title, subtitle):
        self.make_label(
            self.content, title, 26, TEXT_PRIMARY, "bold"
        ).pack(anchor="w", padx=36, pady=(26, 2))
        self.make_label(
            self.content, subtitle, 13, TEXT_MUTED
        ).pack(anchor="w", padx=36, pady=(0, 20))

    def show_section(self, section):
        self.current_section = section
        if hasattr(self, "topbar_title") and self.topbar_title.winfo_exists():
            self.topbar_title.configure(text=section)

        for name, button in self.nav_buttons.items():
            is_active = name == section
            button.configure(
                fg_color=SIDEBAR_ACTIVE if is_active else "transparent",
                text_color="#FFFFFF" if is_active else TEXT_ON_DARK,
                font=(FONT_FAMILY, 13, "bold" if is_active else "normal")
            )

        self.clear_content()

        pages = {
            "Overview": self.show_overview,
            "Deposit Money": self.show_deposit,
            "Withdraw Money": self.show_withdraw,
            "Transfer Money": self.show_transfer,
            "Transactions": self.show_transactions,
            "My Profile": self.show_profile
        }
        pages[section]()

    # ======================================================
    # OVERVIEW
    # ======================================================

    def show_overview(self):
        account = self.current_account
        details = self.bank.get_account_details(account)

        # Greeting Banner
        hero = ctk.CTkFrame(
            self.content, fg_color=SIDEBAR, corner_radius=16
        )
        hero.pack(fill="x", padx=36, pady=(26, 16))

        self.make_label(
            hero, "PERSONAL BANKING", 10, GOLD, "bold"
        ).pack(anchor="w", padx=26, pady=(22, 4))
        self.make_label(
            hero, f"Welcome back, {account.customer_name}",
            26, "#FFFFFF", "bold", wraplength=740
        ).pack(anchor="w", padx=26, pady=(0, 4))
        self.make_label(
            hero, "Here is a quick snapshot of your account today.",
            13, TEXT_SUB_DARK
        ).pack(anchor="w", padx=26, pady=(0, 22))

        # 3-Column KPI Summary Row
        kpi_row = ctk.CTkFrame(self.content, fg_color="transparent")
        kpi_row.pack(fill="x", padx=36, pady=(0, 22))
        kpi_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="kpi")

        # Card 1: Available Balance
        bal_card = ctk.CTkFrame(kpi_row, fg_color=GREEN, corner_radius=14)
        bal_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.make_label(
            bal_card, "AVAILABLE BALANCE", 10, "#D9F0E6", "bold"
        ).pack(anchor="w", padx=22, pady=(18, 4))
        self.make_label(
            bal_card, f"₹ {account.balance:,.2f}", 25, "#FFFFFF", "bold"
        ).pack(anchor="w", padx=22, pady=(0, 18))

        # Card 2: Account Number + Copy Button
        acc_card = ctk.CTkFrame(
            kpi_row, fg_color=CARD, corner_radius=14,
            border_width=1, border_color=BORDER
        )
        acc_card.grid(row=0, column=1, sticky="nsew", padx=8)
        top_acc = ctk.CTkFrame(acc_card, fg_color="transparent")
        top_acc.pack(fill="x", padx=22, pady=(16, 4))
        self.make_label(top_acc, "ACCOUNT NUMBER", 10, TEXT_MUTED, "bold").pack(side="left")
        ctk.CTkButton(
            top_acc, text="Copy", width=52, height=24, corner_radius=6,
            fg_color=SLATE_BTN, hover_color="#D4E2DC", text_color=SIDEBAR,
            font=(FONT_FAMILY, 11, "bold"),
            command=lambda: self.copy_to_clipboard(account.account_number, "Account number copied")
        ).pack(side="right")
        self.make_label(
            acc_card, str(account.account_number), 20, TEXT_PRIMARY, "bold"
        ).pack(anchor="w", padx=22, pady=(0, 18))

        # Card 3: Account Status
        status_card = ctk.CTkFrame(
            kpi_row, fg_color=CARD, corner_radius=14,
            border_width=1, border_color=BORDER
        )
        status_card.grid(row=0, column=2, sticky="nsew", padx=(8, 0))
        self.make_label(
            status_card, "ACCOUNT STATUS", 10, TEXT_MUTED, "bold"
        ).pack(anchor="w", padx=22, pady=(18, 6))
        status_text = str(details.get("status", "Active")).upper()
        is_active = status_text == "ACTIVE"
        badge = ctk.CTkFrame(
            status_card,
            fg_color=GREEN_SOFT if is_active else RED_SOFT,
            corner_radius=20
        )
        badge.pack(anchor="w", padx=22, pady=(0, 18))
        self.make_label(
            badge, f"●  {status_text}", 12,
            GREEN if is_active else RED, "bold"
        ).pack(padx=12, pady=4)

        # Quick Actions
        self.make_label(
            self.content, "Quick actions", 16, TEXT_PRIMARY, "bold"
        ).pack(anchor="w", padx=36, pady=(0, 10))

        actions = ctk.CTkFrame(self.content, fg_color="transparent")
        actions.pack(anchor="w", padx=36, pady=(0, 24))
        for label, primary, section in [
            ("＋  Deposit Money", True, "Deposit Money"),
            ("−  Withdraw Money", False, "Withdraw Money"),
            ("⇄  Transfer Money", False, "Transfer Money")
        ]:
            self.make_button(
                actions, label,
                lambda target=section: self.show_section(target),
                primary=primary, width=175, height=42
            ).pack(side="left", padx=(0, 10))

        # Recent Transactions
        rec_header = ctk.CTkFrame(self.content, fg_color="transparent")
        rec_header.pack(fill="x", padx=36, pady=(0, 10))
        self.make_label(
            rec_header, "Recent transactions", 16, TEXT_PRIMARY, "bold"
        ).pack(side="left")
        ctk.CTkButton(
            rec_header, text="View all  →", width=90, height=28,
            fg_color="transparent", hover_color=SLATE_BTN,
            text_color=GREEN, font=(FONT_FAMILY, 12, "bold"),
            command=lambda: self.show_section("Transactions")
        ).pack(side="right")

        transactions = self.bank.get_transactions(account)[:5]
        self._render_transaction_table(self.content, transactions, padx=36)

    def _render_transaction_table(self, parent, transactions, padx=36):
        if not transactions:
            empty = ctk.CTkFrame(
                parent, fg_color=CARD, corner_radius=12,
                border_width=1, border_color=BORDER
            )
            empty.pack(fill="x", padx=padx, pady=(0, 26))
            self.make_label(
                empty, "No transactions yet. Your account activity will appear here.",
                13, TEXT_MUTED
            ).pack(anchor="w", padx=20, pady=22)
            return

        table = ctk.CTkFrame(
            parent, fg_color=CARD, corner_radius=14,
            border_width=1, border_color=BORDER
        )
        table.pack(fill="x", padx=padx, pady=(0, 26))

        # Column headers
        header = ctk.CTkFrame(table, fg_color="#EAF1ED", corner_radius=0)
        header.pack(fill="x", padx=1, pady=(1, 0))
        for col, width in [
            ("DATE", 155), ("TYPE", 125), ("AMOUNT", 135), ("DETAILS", 260)
        ]:
            self.make_label(
                header, col, 10, SIDEBAR, "bold", width=width, anchor="w"
            ).pack(side="left", padx=14, pady=12)

        for idx, item in enumerate(transactions):
            if idx > 0:
                ctk.CTkFrame(table, fg_color=BORDER, height=1).pack(fill="x", padx=12)

            row = ctk.CTkFrame(table, fg_color="transparent")
            row.pack(fill="x", padx=1, pady=2)

            tx_type = str(item.get("type", "-"))
            amount = Decimal(str(item.get("amount", "0")))
            is_credit = self._is_credit(tx_type)
            amt_color = GREEN if is_credit else RED
            amt_text = f"+ ₹ {amount:,.2f}" if is_credit else f"− ₹ {amount:,.2f}"

            self.make_label(
                row, str(item.get("date", "-")), 12, TEXT_MUTED,
                width=155, anchor="w"
            ).pack(side="left", padx=14, pady=12)
            self.make_label(
                row, tx_type, 12, TEXT_PRIMARY, "bold",
                width=125, anchor="w"
            ).pack(side="left", padx=14, pady=12)
            self.make_label(
                row, amt_text, 12, amt_color, "bold",
                width=135, anchor="w"
            ).pack(side="left", padx=14, pady=12)
            self.make_label(
                row, str(item.get("details", "-")), 12, TEXT_PRIMARY,
                anchor="w", justify="left", wraplength=320
            ).pack(side="left", fill="x", expand=True, padx=14, pady=12)

    # ======================================================
    # TRANSACTION FORM HELPER
    # ======================================================

    def create_transaction_form(self, title, subtitle, button_text, fields, action):
        self.page_heading(title, subtitle)

        card = ctk.CTkFrame(
            self.content, fg_color=CARD, corner_radius=16,
            border_width=1, border_color=BORDER, width=540
        )
        card.pack(anchor="w", padx=36, pady=(0, 26))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=26)

        self.make_label(
            inner, "Transaction details", 17, TEXT_PRIMARY, "bold"
        ).pack(anchor="w")
        self.make_label(
            inner, f"Available balance: ₹ {self.current_account.balance:,.2f}",
            12, GREEN, "bold"
        ).pack(anchor="w", pady=(3, 14))

        entries = {}
        entry_list = []
        for field_name, placeholder, is_password in fields:
            self.make_label(
                inner, field_name.replace("_", " ").upper(),
                11, TEXT_PRIMARY, "bold"
            ).pack(anchor="w", pady=(8, 5))
            entry = self.make_entry(
                inner, placeholder, show="•" if is_password else None, width=460
            )
            entry.pack(fill="x")
            entries[field_name] = entry
            entry_list.append(entry)

        message = self.make_label(inner, "", 12, RED, wraplength=440, justify="left")
        message.pack(anchor="w", pady=(10, 6))

        def submit():
            action(entries, message)

        self.make_button(
            inner, button_text, submit, True, 460
        ).pack(fill="x", pady=(4, 0))

        if entry_list:
            entry_list[0].focus()
            entry_list[-1].bind("<Return>", lambda _e: submit())

    # ======================================================
    # DEPOSIT / WITHDRAW / TRANSFER
    # ======================================================

    def show_deposit(self):
        self.create_transaction_form(
            "Deposit Money",
            "Add funds to your YOURBANK account.",
            "CONFIRM DEPOSIT",
            [("amount", "Enter deposit amount (₹)", False)],
            self.process_deposit
        )

    def process_deposit(self, entries, message_label):
        amount = entries["amount"].get().strip()
        success, message = self.bank.deposit_money(
            self.current_account, amount
        )
        self.show_message(message_label, message, success)
        if success:
            entries["amount"].delete(0, "end")
            self.show_toast(message, success=True)
            self.show_section("Deposit Money")

    def show_withdraw(self):
        self.create_transaction_form(
            "Withdraw Money",
            "Withdraw funds while maintaining the required minimum balance.",
            "CONFIRM WITHDRAWAL",
            [("amount", "Enter withdrawal amount (₹)", False)],
            self.process_withdraw
        )

    def process_withdraw(self, entries, message_label):
        amount = entries["amount"].get().strip()
        success, message = self.bank.withdraw_money(
            self.current_account, amount
        )
        self.show_message(message_label, message, success)
        if success:
            entries["amount"].delete(0, "end")
            self.show_toast(message, success=True)
            self.show_section("Withdraw Money")

    def show_transfer(self):
        self.create_transaction_form(
            "Transfer Money",
            "Send money instantly to another active YOURBANK account.",
            "SEND MONEY",
            [
                ("receiver", "Enter receiver account number", False),
                ("amount", "Enter transfer amount (₹)", False)
            ],
            self.process_transfer
        )

    def process_transfer(self, entries, message_label):
        receiver = entries["receiver"].get().strip()
        amount = entries["amount"].get().strip()

        if not receiver or not amount:
            self.show_message(
                message_label, "Please enter receiver account number and amount."
            )
            return

        success, message = self.bank.transfer_money(
            self.current_account, receiver, amount
        )
        self.show_message(message_label, message, success)
        if success:
            entries["receiver"].delete(0, "end")
            entries["amount"].delete(0, "end")
            self.show_toast(message, success=True)
            self.show_section("Transfer Money")

    # ======================================================
    # TRANSACTION HISTORY
    # ======================================================

    def show_transactions(self):
        self.page_heading(
            "Transaction History",
            "Complete record of your account activity."
        )
        transactions = self.bank.get_transactions(self.current_account)
        self._render_transaction_table(self.content, transactions, padx=36)

    # ======================================================
    # PROFILE
    # ======================================================

    def show_profile(self):
        account = self.current_account
        details = self.bank.get_account_details(account)

        self.page_heading(
            "My Profile",
            "View and manage your account information."
        )

        card = ctk.CTkFrame(
            self.content, fg_color=CARD, corner_radius=16,
            border_width=1, border_color=BORDER, width=540
        )
        card.pack(anchor="w", padx=36, pady=(0, 20))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=26, pady=22)

        profile_rows = [
            ("Customer Name", details["customer_name"]),
            ("Account Number", details["account_number"]),
            ("Account Status", details["status"]),
            ("Account Created", details["created_at"]),
            ("Available Balance", f"₹ {account.balance:,.2f}")
        ]

        for idx, (key, value) in enumerate(profile_rows):
            if idx > 0:
                ctk.CTkFrame(inner, fg_color=BORDER, height=1).pack(fill="x", pady=10)
            row = ctk.CTkFrame(inner, fg_color="transparent")
            row.pack(fill="x")
            self.make_label(row, key, 13, TEXT_MUTED).pack(side="left")
            self.make_label(
                row, str(value), 13,
                GREEN if key == "Available Balance" else TEXT_PRIMARY, "bold"
            ).pack(side="right")

        btn_row = ctk.CTkFrame(self.content, fg_color="transparent")
        btn_row.pack(anchor="w", padx=36, pady=(0, 26))
        self.make_button(
            btn_row, "Update Customer Name",
            self.show_update_name, False, 210
        ).pack(side="left", padx=(0, 12))
        self.make_button(
            btn_row, "Change Password",
            self.show_change_password, False, 190
        ).pack(side="left")

    def show_update_name(self):
        self.clear_content()
        self.page_heading("Update Name", "Change the display name on your account.")

        card = ctk.CTkFrame(
            self.content, fg_color=CARD, corner_radius=16,
            border_width=1, border_color=BORDER, width=500
        )
        card.pack(anchor="w", padx=36, pady=(0, 26))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=26, pady=24)

        self.make_label(inner, "NEW CUSTOMER NAME", 11, TEXT_PRIMARY, "bold").pack(anchor="w", pady=(0, 6))
        entry = self.make_entry(inner, "Enter new customer name", width=420)
        entry.insert(0, self.current_account.customer_name)
        entry.pack(fill="x", pady=(0, 6))

        message = self.make_label(inner, "", 12, RED)
        message.pack(anchor="w", pady=(4, 8))

        def update():
            success, result = self.bank.update_customer_name(
                self.current_account, entry.get()
            )
            self.show_message(message, result, success)
            if success:
                self.refresh_identity_labels()
                self.show_toast("Customer name updated", success=True)
                self.show_section("My Profile")

        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack(fill="x", pady=(4, 0))
        self.make_button(btn_row, "SAVE NAME", update, True, 180).pack(side="left", padx=(0, 10))
        self.make_button(
            btn_row, "Cancel", lambda: self.show_section("My Profile"), False, 120
        ).pack(side="left")

        entry.focus()
        entry.bind("<Return>", lambda _e: update())

    def show_change_password(self):
        self.clear_content()
        self.page_heading(
            "Change Password",
            "Use your current password to set a new password."
        )

        card = ctk.CTkFrame(
            self.content, fg_color=CARD, corner_radius=16,
            border_width=1, border_color=BORDER, width=500
        )
        card.pack(anchor="w", padx=36, pady=(0, 26))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=26, pady=24)

        self.make_label(inner, "CURRENT PASSWORD", 11, TEXT_PRIMARY, "bold").pack(anchor="w", pady=(0, 5))
        old_wrap, old_entry = self.make_password_field(inner, "Current password")
        old_wrap.pack(fill="x", pady=(0, 12))

        self.make_label(inner, "NEW PASSWORD", 11, TEXT_PRIMARY, "bold").pack(anchor="w", pady=(0, 5))
        new_wrap, new_entry = self.make_password_field(inner, "Minimum 8 characters")
        new_wrap.pack(fill="x", pady=(0, 12))

        self.make_label(inner, "CONFIRM NEW PASSWORD", 11, TEXT_PRIMARY, "bold").pack(anchor="w", pady=(0, 5))
        confirm_entry = self.make_entry(inner, "Confirm new password", show="•", width=420)
        confirm_entry.pack(fill="x", pady=(0, 6))

        message = self.make_label(inner, "", 12, RED, wraplength=410, justify="left")
        message.pack(anchor="w", pady=(4, 8))

        def change():
            old_password = old_entry.get()
            new_password = new_entry.get()
            confirm_password = confirm_entry.get()

            if not old_password or not new_password or not confirm_password:
                self.show_message(message, "Please fill in all fields.")
                return

            if new_password != confirm_password:
                self.show_message(message, "New passwords do not match.")
                return

            success, result = self.bank.change_customer_password(
                self.current_account, old_password, new_password
            )
            self.show_message(message, result, success)
            if success:
                self.show_toast(result, success=True)
                self.show_section("My Profile")

        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack(fill="x", pady=(4, 0))
        self.make_button(btn_row, "UPDATE PASSWORD", change, True, 190).pack(side="left", padx=(0, 10))
        self.make_button(
            btn_row, "Cancel", lambda: self.show_section("My Profile"), False, 120
        ).pack(side="left")

        old_entry.focus()
        confirm_entry.bind("<Return>", lambda _e: change())

    # ======================================================
    # LOGOUT
    # ======================================================

    def logout(self):
        confirm = messagebox.askyesno(
            "Logout", "Are you sure you want to logout?"
        )
        if confirm:
            self.current_account = None
            self.create_login_screen()


# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":
    app = YourBankApp()
    app.mainloop()