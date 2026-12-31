
import json
import os
import secrets
import hashlib
import hmac
from decimal import Decimal, InvalidOperation
from datetime import datetime


# ==========================================
# BANK CONFIGURATION
# ==========================================

BANK_NAME = "YOURBANK"
FILE_NAME = "bank.json"

MINIMUM_BALANCE = Decimal("500.00")
PASSWORD_ITERATIONS = 200_000


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_amount(message):
    """Take and validate a positive monetary amount."""

    try:
        amount = Decimal(input(message).strip())

        if not amount.is_finite() or amount <= 0:
            print("Please enter a valid positive amount!")
            return None

        return amount.quantize(Decimal("0.01"))

    except InvalidOperation:
        print("Invalid amount! Please enter numbers only.")
        return None


def hash_password(password, salt):
    """Securely hash a password using PBKDF2."""

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        PASSWORD_ITERATIONS
    ).hex()


def format_money(amount):
    return f"Rs. {Decimal(str(amount)):,.2f}"


def current_time():
    return datetime.now().strftime("%d-%m-%Y %H:%M:%S")


# ==========================================
# BANK ACCOUNT CLASS
# ==========================================

class BankAccount:

    def __init__(self, data, manager):

        self.manager = manager

        self.account_number = str(data["account_number"])
        self.customer_name = data["customer_name"]

        self.password_hash = data["password_hash"]
        self.salt = data["salt"]

        self.balance = Decimal(str(data.get("balance", "0.00")))

        self.transactions = data.get("transactions", [])

        self.status = data.get("status", "Active")
        self.created_at = data.get("created_at", current_time())

    # --------------------------------------
    # CONVERT ACCOUNT INTO DICTIONARY
    # --------------------------------------

    def to_dict(self):

        return {
            "account_number": self.account_number,
            "customer_name": self.customer_name,
            "password_hash": self.password_hash,
            "salt": self.salt,
            "balance": str(self.balance),
            "transactions": self.transactions,
            "status": self.status,
            "created_at": self.created_at
        }

    # --------------------------------------
    # PASSWORD VERIFICATION
    # --------------------------------------

    def verify_password(self, password):

        entered_hash = hash_password(password, self.salt)

        return hmac.compare_digest(
            entered_hash,
            self.password_hash
        )

    # --------------------------------------
    # TRANSACTION RECORD
    # --------------------------------------

    def add_transaction(self, transaction_type, amount, details):

        transaction = {
            "transaction_id": secrets.token_hex(6).upper(),
            "type": transaction_type,
            "amount": str(amount),
            "details": details,
            "date": current_time()
        }

        self.transactions.append(transaction)

    # --------------------------------------
    # CHECK ACCOUNT STATUS
    # --------------------------------------

    def is_active(self):

        if self.status != "Active":
            print("Your account is not active!")
            return False

        return True

    # --------------------------------------
    # DEPOSIT
    # --------------------------------------

    def deposit(self):

        if not self.is_active():
            return

        amount = get_amount("Enter deposit amount: Rs. ")

        if amount is None:
            return

        old_balance = self.balance

        self.balance += amount

        self.add_transaction(
            "Deposit",
            amount,
            "Money deposited successfully"
        )

        if not self.manager.save_accounts():

            self.balance = old_balance
            self.transactions.pop()

            print("Transaction failed! Data could not be saved.")
            return

        print("\nDeposit successful!")
        print("Deposited:", format_money(amount))
        print("New balance:", format_money(self.balance))

    # --------------------------------------
    # WITHDRAW
    # --------------------------------------

    def withdraw(self):

        if not self.is_active():
            return

        amount = get_amount("Enter withdrawal amount: Rs. ")

        if amount is None:
            return

        if self.balance - amount < MINIMUM_BALANCE:

            print("Insufficient balance!")
            print(
                "Minimum balance required:",
                format_money(MINIMUM_BALANCE)
            )
            return

        old_balance = self.balance

        self.balance -= amount

        self.add_transaction(
            "Withdrawal",
            amount,
            "Money withdrawn successfully"
        )

        if not self.manager.save_accounts():

            self.balance = old_balance
            self.transactions.pop()

            print("Transaction failed! Data could not be saved.")
            return

        print("\nWithdrawal successful!")
        print("Withdrawn:", format_money(amount))
        print("Remaining balance:", format_money(self.balance))

    # --------------------------------------
    # MONEY TRANSFER
    # --------------------------------------

    def transfer(self):

        if not self.is_active():
            return

        receiver_number = input(
            "Enter receiver account number: "
        ).strip()

        receiver = self.manager.find_account(receiver_number)

        if receiver is None:

            print("Receiver account not found!")
            return

        if receiver is self:

            print("You cannot transfer money to your own account!")
            return

        if not receiver.is_active():
            return

        amount = get_amount("Enter transfer amount: Rs. ")

        if amount is None:
            return

        if self.balance - amount < MINIMUM_BALANCE:

            print("Insufficient balance!")
            print(
                "Minimum balance required:",
                format_money(MINIMUM_BALANCE)
            )
            return

        # Store old values for rollback if saving fails
        old_sender_balance = self.balance
        old_receiver_balance = receiver.balance

        sender_transaction_count = len(self.transactions)
        receiver_transaction_count = len(receiver.transactions)

        # Update both accounts
        self.balance -= amount
        receiver.balance += amount

        # Sender transaction
        self.add_transaction(
            "Transfer",
            amount,
            f"Sent to account {receiver.account_number}"
        )

        # Receiver transaction
        receiver.add_transaction(
            "Received",
            amount,
            f"Received from account {self.account_number}"
        )

        # Save both accounts together
        if not self.manager.save_accounts():

            self.balance = old_sender_balance
            receiver.balance = old_receiver_balance

            del self.transactions[sender_transaction_count:]
            del receiver.transactions[receiver_transaction_count:]

            print("Transfer failed! Changes rolled back.")
            return

        print("\nTransfer successful!")
        print("Transferred:", format_money(amount))
        print("Receiver:", receiver.account_number)
        print("Remaining balance:", format_money(self.balance))

    # --------------------------------------
    # ACCOUNT DETAILS
    # --------------------------------------

    def show_details(self):

        print("\n========== ACCOUNT DETAILS ==========")

        print("Bank:", BANK_NAME)
        print("Customer:", self.customer_name)
        print("Account Number:", self.account_number)
        print("Balance:", format_money(self.balance))
        print("Status:", self.status)
        print("Created At:", self.created_at)

        print("=====================================")

    # --------------------------------------
    # TRANSACTION HISTORY
    # --------------------------------------

    def transaction_history(self):

        print("\n========== TRANSACTION HISTORY ==========")

        if not self.transactions:

            print("No transactions found!")

        else:

            for transaction in reversed(self.transactions):

                print("\nTransaction ID:", transaction["transaction_id"])
                print("Type:", transaction["type"])
                print("Amount:", format_money(transaction["amount"]))
                print("Details:", transaction["details"])
                print("Date:", transaction["date"])

        print("\n=========================================")

    # --------------------------------------
    # UPDATE CUSTOMER NAME
    # --------------------------------------

    def update_name(self):

        if not self.is_active():
            return

        new_name = input("Enter new customer name: ").strip()

        if not new_name:

            print("Name cannot be empty!")
            return

        old_name = self.customer_name
        self.customer_name = new_name

        if not self.manager.save_accounts():

            self.customer_name = old_name
            print("Unable to update name!")
            return

        print("Customer name updated successfully!")

    # --------------------------------------
    # CHANGE PASSWORD
    # --------------------------------------

    def change_password(self):

        old_password = input("Enter current password: ")

        if not self.verify_password(old_password):

            print("Incorrect current password!")
            return

        new_password = input("Enter new password: ")

        if len(new_password) < 8:

            print("Password must contain at least 8 characters!")
            return

        confirm_password = input("Confirm new password: ")

        if new_password != confirm_password:

            print("Passwords do not match!")
            return

        old_hash = self.password_hash
        old_salt = self.salt

        new_salt = secrets.token_bytes(16).hex()

        self.salt = new_salt
        self.password_hash = hash_password(new_password, new_salt)

        if not self.manager.save_accounts():

            self.password_hash = old_hash
            self.salt = old_salt

            print("Unable to update password!")
            return

        print("Password changed successfully!")


# ==========================================
# BANK MANAGER CLASS
# ==========================================

class BankManager:

    def __init__(self):

        self.accounts = {}

        self.load_accounts()

    # --------------------------------------
    # LOAD ACCOUNTS FROM JSON
    # --------------------------------------

    def load_accounts(self):

        if not os.path.exists(FILE_NAME):
            return

        try:

            with open(FILE_NAME, "r", encoding="utf-8") as file:
                data = json.load(file)

            account_data = data.get("accounts", {})

            if not isinstance(account_data, dict):
                print("Invalid account data in bank.json!")
                return

            for account_number, details in account_data.items():

                try:

                    if not isinstance(details, dict):
                        continue

                    account = BankAccount(details, self)

                    self.accounts[str(account_number)] = account

                except (KeyError, ValueError, TypeError) as error:

                    print("Skipping invalid account:", account_number)
                    print("Reason:", error)

        except json.JSONDecodeError:

            print("Bank data file contains invalid JSON!")

        except OSError as error:

            print("Unable to read bank data:", error)

    # --------------------------------------
    # SAVE ALL ACCOUNTS
    # --------------------------------------

    def save_accounts(self):

        data = {
            "accounts": {
                account_number: account.to_dict()
                for account_number, account in self.accounts.items()
            }
        }

        temp_file = FILE_NAME + ".tmp"

        try:

            with open(temp_file, "w", encoding="utf-8") as file:

                json.dump(data, file, indent=4)

            os.replace(temp_file, FILE_NAME)

            return True

        except (OSError, TypeError, ValueError) as error:

            print("Unable to save bank data:", error)

            if os.path.exists(temp_file):
                os.remove(temp_file)

            return False

    # --------------------------------------
    # FIND ACCOUNT
    # --------------------------------------

    def find_account(self, account_number):

        return self.accounts.get(str(account_number))

    # --------------------------------------
    # GENERATE UNIQUE ACCOUNT NUMBER
    # --------------------------------------

    def generate_account_number(self):

        while True:

            account_number = str(
                secrets.randbelow(9_000_000_000) + 1_000_000_000
            )

            if account_number not in self.accounts:
                return account_number

    # --------------------------------------
    # CREATE NEW ACCOUNT
    # --------------------------------------

    def create_account(self):

        print("\n========== CREATE NEW ACCOUNT ==========")

        name = input("Enter customer name: ").strip()

        if not name:

            print("Customer name cannot be empty!")
            return

        password = input("Set password (minimum 8 characters): ")

        if len(password) < 8:

            print("Password must contain at least 8 characters!")
            return

        confirm_password = input("Confirm password: ")

        if password != confirm_password:

            print("Passwords do not match!")
            return

        initial_deposit = get_amount(
            "Enter initial deposit (minimum Rs.500): Rs. "
        )

        if initial_deposit is None:
            return

        if initial_deposit < MINIMUM_BALANCE:

            print("Initial deposit must be at least Rs.500!")
            return

        account_number = self.generate_account_number()

        salt = secrets.token_bytes(16).hex()

        account_data = {

            "account_number": account_number,
            "customer_name": name,
            "password_hash": hash_password(password, salt),
            "salt": salt,
            "balance": str(initial_deposit),
            "transactions": [],
            "status": "Active",
            "created_at": current_time()
        }

        account = BankAccount(account_data, self)

        account.add_transaction(
            "Initial Deposit",
            initial_deposit,
            "Account opening deposit"
        )

        self.accounts[account_number] = account

        if not self.save_accounts():

            del self.accounts[account_number]

            print("Account creation failed!")
            return

        print("\nAccount created successfully!")
        print("Account Number:", account_number)
        print("Customer Name:", name)
        print("Initial Balance:", format_money(initial_deposit))

    # --------------------------------------
    # CUSTOMER LOGIN
    # --------------------------------------

    def login_account(self):

        print("\n========== CUSTOMER LOGIN ==========")

        account_number = input("Enter account number: ").strip()

        account = self.find_account(account_number)

        if account is None:

            print("Account not found!")
            return

        if not account.is_active():
            return

        for attempt in range(3):

            password = input("Enter password: ")

            if account.verify_password(password):

                print("\nLogin successful!")
                self.customer_menu(account)
                return

            remaining = 2 - attempt

            if remaining > 0:
                print("Incorrect password! Attempts remaining:", remaining)

        print("Too many failed attempts!")

    # --------------------------------------
    # CUSTOMER DASHBOARD
    # --------------------------------------

    def customer_menu(self, account):

        while True:

            print("\n========== CUSTOMER DASHBOARD ==========")
            print("Welcome,", account.customer_name)
            print("1. Deposit Money")
            print("2. Withdraw Money")
            print("3. Transfer Money")
            print("4. Account Details")
            print("5. Transaction History")
            print("6. Update Customer Name")
            print("7. Change Password")
            print("8. Logout")

            choice = input("Enter your choice: ").strip()

            if choice == "1":
                account.deposit()

            elif choice == "2":
                account.withdraw()

            elif choice == "3":
                account.transfer()

            elif choice == "4":
                account.show_details()

            elif choice == "5":
                account.transaction_history()

            elif choice == "6":
                account.update_name()

            elif choice == "7":
                account.change_password()

            elif choice == "8":

                print("Logged out successfully!")
                break

            else:
                print("Invalid choice! Try again.")


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    bank = BankManager()

    while True:

        print("\n========================================")
        print("             WELCOME TO YOURBANK")
        print("========================================")

        print("1. Create New Account")
        print("2. Customer Login")
        print("3. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":

            bank.create_account()

        elif choice == "2":

            bank.login_account()

        elif choice == "3":

            print("\nThank you for using YOURBANK!")
            print("Have a great day!")
            break

        else:

            print("Invalid choice! Please try again.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
