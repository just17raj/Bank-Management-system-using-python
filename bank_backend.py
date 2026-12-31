
import json
import os
import secrets
import hashlib
import hmac

from decimal import Decimal, InvalidOperation
from datetime import datetime


# ==========================================
# YOURBANK CONFIGURATION
# ==========================================

BANK_NAME = "YOURBANK"
FILE_NAME = "bank.json"

MINIMUM_BALANCE = Decimal("500.00")
PASSWORD_ITERATIONS = 200_000


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def current_time():
    return datetime.now().strftime("%d-%m-%Y %H:%M:%S")


def format_money(amount):
    return f"Rs. {Decimal(str(amount)):,.2f}"


def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        PASSWORD_ITERATIONS
    ).hex()


def validate_amount(amount):

    try:
        value = Decimal(str(amount))

        if not value.is_finite() or value <= 0:
            return None

        return value.quantize(Decimal("0.01"))

    except (InvalidOperation, ValueError, TypeError):
        return None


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

    # Convert account into dictionary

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

    # Verify password

    def verify_password(self, password):

        entered_hash = hash_password(password, self.salt)

        return hmac.compare_digest(
            entered_hash,
            self.password_hash
        )

    # Add transaction

    def add_transaction(self, transaction_type, amount, details):

        transaction = {
            "transaction_id": secrets.token_hex(6).upper(),
            "type": transaction_type,
            "amount": str(amount),
            "details": details,
            "date": current_time()
        }

        self.transactions.append(transaction)

    # Check status

    def is_active(self):

        return self.status == "Active"


# ==========================================
# BANK MANAGER CLASS
# ==========================================

class BankManager:

    def __init__(self):

        self.accounts = {}
        self.load_accounts()

    # ======================================
    # LOAD ACCOUNTS
    # ======================================

    def load_accounts(self):

        if not os.path.exists(FILE_NAME):
            return

        try:

            with open(FILE_NAME, "r", encoding="utf-8") as file:
                data = json.load(file)

            account_data = data.get("accounts", {})

            if not isinstance(account_data, dict):
                print("Invalid bank data!")
                return

            for account_number, details in account_data.items():

                try:

                    account = BankAccount(details, self)

                    self.accounts[str(account_number)] = account

                except (KeyError, ValueError, TypeError) as error:

                    print("Invalid account skipped:", error)

        except json.JSONDecodeError:

            print("Bank JSON file is corrupted!")

        except OSError as error:

            print("Unable to load bank data:", error)

    # ======================================
    # SAVE ACCOUNTS
    # ======================================

    def save_accounts(self):

        data = {
            "accounts": {
                number: account.to_dict()
                for number, account in self.accounts.items()
            }
        }

        temp_file = FILE_NAME + ".tmp"

        try:

            with open(temp_file, "w", encoding="utf-8") as file:

                json.dump(data, file, indent=4)

                file.flush()
                os.fsync(file.fileno())

            os.replace(temp_file, FILE_NAME)

            return True

        except (OSError, TypeError, ValueError) as error:

            print("Save error:", error)

            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except OSError:
                    pass

            return False

    # ======================================
    # FIND ACCOUNT
    # ======================================

    def find_account(self, account_number):

        return self.accounts.get(str(account_number))

    # ======================================
    # GENERATE ACCOUNT NUMBER
    # ======================================

    def generate_account_number(self):

        while True:

            number = str(
                secrets.randbelow(9_000_000_000) + 1_000_000_000
            )

            if number not in self.accounts:
                return number

    # ======================================
    # CREATE ACCOUNT - GUI
    # ======================================

    def create_account_gui(self, name, password, initial_deposit):

        name = name.strip()

        if not name:
            return False, "Customer name cannot be empty!", None

        if len(password) < 8:
            return False, "Password must contain at least 8 characters!", None

        amount = validate_amount(initial_deposit)

        if amount is None:
            return False, "Enter a valid deposit amount!", None

        if amount < MINIMUM_BALANCE:
            return False, "Minimum initial deposit is Rs.500!", None

        account_number = self.generate_account_number()

        salt = secrets.token_bytes(16).hex()

        account_data = {
            "account_number": account_number,
            "customer_name": name,
            "password_hash": hash_password(password, salt),
            "salt": salt,
            "balance": str(amount),
            "transactions": [],
            "status": "Active",
            "created_at": current_time()
        }

        account = BankAccount(account_data, self)

        account.add_transaction(
            "Initial Deposit",
            amount,
            "Account opening deposit"
        )

        self.accounts[account_number] = account

        if not self.save_accounts():

            del self.accounts[account_number]

            return False, "Account creation failed!", None

        return True, "Account created successfully!", account_number

    # ======================================
    # CUSTOMER LOGIN - GUI
    # ======================================

    def authenticate(self, account_number, password):

        account = self.find_account(account_number)

        if account is None:
            return False, "Account not found!", None

        if not account.is_active():
            return False, "Account is not active!", None

        if not account.verify_password(password):
            return False, "Incorrect password!", None

        return True, "Login successful!", account

    # ======================================
    # DEPOSIT - GUI
    # ======================================

    def deposit_money(self, account, amount):

        if not account.is_active():
            return False, "Account is not active!"

        amount = validate_amount(amount)

        if amount is None:
            return False, "Invalid deposit amount!"

        old_balance = account.balance
        old_count = len(account.transactions)

        account.balance += amount

        account.add_transaction(
            "Deposit",
            amount,
            "Money deposited successfully"
        )

        if not self.save_accounts():

            account.balance = old_balance
            del account.transactions[old_count:]

            return False, "Transaction could not be saved!"

        return True, f"Deposit successful! Balance: {format_money(account.balance)}"

    # ======================================
    # WITHDRAW - GUI
    # ======================================

    def withdraw_money(self, account, amount):

        if not account.is_active():
            return False, "Account is not active!"

        amount = validate_amount(amount)

        if amount is None:
            return False, "Invalid withdrawal amount!"

        if account.balance - amount < MINIMUM_BALANCE:
            return False, "Minimum balance of Rs.500 must be maintained!"

        old_balance = account.balance
        old_count = len(account.transactions)

        account.balance -= amount

        account.add_transaction(
            "Withdrawal",
            amount,
            "Money withdrawn successfully"
        )

        if not self.save_accounts():

            account.balance = old_balance
            del account.transactions[old_count:]

            return False, "Transaction could not be saved!"

        return True, f"Withdrawal successful! Balance: {format_money(account.balance)}"

    # ======================================
    # TRANSFER MONEY - GUI
    # ======================================

    def transfer_money(self, sender, receiver_number, amount):

        if not sender.is_active():
            return False, "Sender account is not active!"

        receiver = self.find_account(receiver_number)

        if receiver is None:
            return False, "Receiver account not found!"

        if receiver is sender:
            return False, "Cannot transfer to your own account!"

        if not receiver.is_active():
            return False, "Receiver account is not active!"

        amount = validate_amount(amount)

        if amount is None:
            return False, "Invalid transfer amount!"

        if sender.balance - amount < MINIMUM_BALANCE:
            return False, "Insufficient balance!"

        sender_old_balance = sender.balance
        receiver_old_balance = receiver.balance

        sender_count = len(sender.transactions)
        receiver_count = len(receiver.transactions)

        sender.balance -= amount
        receiver.balance += amount

        sender.add_transaction(
            "Transfer",
            amount,
            f"Sent to account {receiver.account_number}"
        )

        receiver.add_transaction(
            "Received",
            amount,
            f"Received from account {sender.account_number}"
        )

        if not self.save_accounts():

            sender.balance = sender_old_balance
            receiver.balance = receiver_old_balance

            del sender.transactions[sender_count:]
            del receiver.transactions[receiver_count:]

            return False, "Transfer failed! Changes rolled back."

        return True, "Money transferred successfully!"

    # ======================================
    # UPDATE CUSTOMER NAME
    # ======================================

    def update_customer_name(self, account, new_name):

        new_name = new_name.strip()

        if not new_name:
            return False, "Name cannot be empty!"

        old_name = account.customer_name

        account.customer_name = new_name

        if not self.save_accounts():

            account.customer_name = old_name

            return False, "Unable to update name!"

        return True, "Customer name updated successfully!"

    # ======================================
    # CHANGE PASSWORD
    # ======================================

    def change_customer_password(
        self, account, old_password, new_password
    ):

        if not account.verify_password(old_password):
            return False, "Current password is incorrect!"

        if len(new_password) < 8:
            return False, "New password must contain 8 characters!"

        old_hash = account.password_hash
        old_salt = account.salt

        new_salt = secrets.token_bytes(16).hex()

        account.salt = new_salt
        account.password_hash = hash_password(new_password, new_salt)

        if not self.save_accounts():

            account.password_hash = old_hash
            account.salt = old_salt

            return False, "Unable to change password!"

        return True, "Password changed successfully!"

    # ======================================
    # GET TRANSACTION HISTORY
    # ======================================

    def get_transactions(self, account):

        return list(reversed(account.transactions))

    # ======================================
    # GET ACCOUNT DETAILS
    # ======================================

    def get_account_details(self, account):

        return {
            "bank_name": BANK_NAME,
            "customer_name": account.customer_name,
            "account_number": account.account_number,
            "balance": account.balance,
            "status": account.status,
            "created_at": account.created_at
        }
