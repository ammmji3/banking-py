import csv
import os
from datetime import datetime
from termcolor import colored

#/////////////////////////////////////////////////////////////////////////////////class Account
class Account:
    def __init__(self, account_type, balance=0, is_active=True, overdraft_count=0):
        self.account_type = account_type
        self.balance = float(balance) if str(balance) not in ["False", "0"] else 0
        self.is_active = is_active if isinstance(is_active, bool) else is_active == "True"
        self.overdraft_count = int(overdraft_count) if str(overdraft_count).isdigit() else 0
        self.transactions = []

    def deposit(self, amount, description="Deposit"):
        if amount <= 0:
            return False, "Deposit amount must be positive"
        self.balance += amount
        transaction = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": "deposit",
            "amount": amount,
            "description": description,
            "balance_after": self.balance
        }
        self.transactions.append(transaction)


        #////////////////////////////////////// Reactivate account if balance becomes non-negative after being deactivated
        if not self.is_active and self.balance >= 0:
            self.is_active = True
            self.overdraft_count = 0

        return True, f"Deposited ${amount:.2f} to {self.account_type} account"

    def withdraw(self, amount, description="Withdrawal"):
        if not self.is_active:
            return False, "Account is deactivated due to overdrafts. Please deposit funds to reactivate."
        if amount <= 0:
            return False, "Withdrawal amount must be positive"
        if self.balance - amount < -100:
            return False, "Withdrawal would exceed overdraft limit of $100"

        # ////////////////////////////////////////////////////////////////////////Check if withdrawal would cause overdraft
        would_overdraft = self.balance - amount < 0

        if would_overdraft:
            # ///////////////////////////////////////////////////////////////////////Apply overdraft fee
            amount_with_fee = amount + 35
            if self.balance - amount_with_fee < -100:
                return False, "Withdrawal with overdraft fee would exceed limit"
            self.balance -= amount_with_fee
            self.overdraft_count += 1
            if self.overdraft_count >= 2:
                self.is_active = False
            transaction = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "type": "withdrawal",
                "amount": amount,
                "description": description,
                "fee": 35,
                "balance_after": self.balance,
                "overdraft": True
            }
        else:
            self.balance -= amount
            transaction = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "type": "withdrawal",
                "amount": amount,
                "description": description,
                "balance_after": self.balance,
                "overdraft": False
            }

        self.transactions.append(transaction)

        if would_overdraft:
            return True, f"Withdrew ${amount:.2f} with $35 overdraft fee from {self.account_type} account"
        else:
            return True, f"Withdrew ${amount:.2f} from {self.account_type} account"

    def get_transaction_history(self):
        return self.transactions

    def get_transaction_details(self, index):
        if 0 <= index < len(self.transactions):
            return self.transactions[index]
        return None

    def to_string(self):
        return f"{self.balance},{self.is_active},{self.overdraft_count}"

#/////////////////////////////////////////////////////////////////////////////////class CheckingAccount
class CheckingAccount(Account):
    def __init__(self, balance=0, is_active=True, overdraft_count=0):
        super().__init__("checking", balance, is_active, overdraft_count)


#/////////////////////////////////////////////////////////////////////////////////class SavingsAccount
class SavingsAccount(Account):
    def __init__(self, balance=0, is_active=True, overdraft_count=0):
        super().__init__("savings", balance, is_active, overdraft_count)


#/////////////////////////////////////////////////////////////////////////////////class Customer
class Customer:
    def __init__(self, account_id, first_name, last_name, password, checking_balance=0,
                 savings_balance=0, checking_active=True, savings_active=True,
                 checking_overdraft=0, savings_overdraft=0):
        self.account_id = account_id
        self.first_name = first_name
        self.last_name = last_name
        self.password = password

        if str(checking_balance) not in ["False", "0"]:
            self.checking = CheckingAccount(checking_balance, checking_active, checking_overdraft)
        else:
            self.checking = None

        if str(savings_balance) not in ["False", "0"]:
            self.savings = SavingsAccount(savings_balance, savings_active, savings_overdraft)
        else:
            self.savings = None

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def validate_password(self, password):
        return self.password == password

    def has_checking_account(self):
        return self.checking is not None

    def has_savings_account(self):
        return self.savings is not None
    

#/////////////////////////////////////////////////////////////////////////////////to_list
    def to_list(self):
        checking_val = self.checking.balance if self.has_checking_account() else False
        savings_val = self.savings.balance if self.has_savings_account() else False

        checking_active = self.checking.is_active if self.has_checking_account() else True
        checking_overdraft = self.checking.overdraft_count if self.has_checking_account() else 0

        savings_active = self.savings.is_active if self.has_savings_account() else True
        savings_overdraft = self.savings.overdraft_count if self.has_savings_account() else 0

        return [
            self.account_id, self.first_name, self.last_name, self.password,checking_val, savings_val,
              checking_active,savings_active,checking_overdraft,savings_overdraft
        ]

#/////////////////////////////////////////////////////////////////////////////////class Bank
class Bank:
    def __init__(self, data_file="bank.csv"):
        self.data_file = data_file
        self.customers = {}
        self.load_data()
#/////////////////////////////////////////////////////////////////////////////////load_data
    def load_data(self):
        try:
            with open(self.data_file, 'r', newline='') as file:
                reader = csv.reader(file)
                next(reader)  # //////////////////////////////////////////////////////////////////////////////////////Skip header row
                for row in reader:
                    if len(row) >= 8:
                        account_id, first_name, last_name, password, checking, savings, active, overdraft_count = row

                        checking_balance = False if checking == "False" else float(checking)
                        savings_balance = False if savings == "False" else float(savings)

                        checking_active = active == "True" if active in ["True", "False"] else True
                        savings_active = active == "True" if active in ["True", "False"] else True

                        checking_overdraft = int(overdraft_count) if overdraft_count.isdigit() else 0
                        savings_overdraft = int(overdraft_count) if overdraft_count.isdigit() else 0

                        customer = Customer( account_id, first_name, last_name, password, checking_balance, savings_balance,
                            checking_active, savings_active,checking_overdraft, savings_overdraft)
                       
                        self.customers[account_id] = customer
        except FileNotFoundError:
            with open(self.data_file, newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["id", "first_name", "last_name", "password", "checking", "savings", "active", "overdraft_count"])
                print(f"Created new data file: {self.data_file}")
        except Exception as e:
            print(f"Error loading data: {e}")
#/////////////////////////////////////////////////////////////////////////////////save_data
    def save_data(self):
        try:
            with open(self.data_file, newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["id", "first_name", "last_name", "password", "checking", "savings", "active", "overdraft_count"])
                for customer in self.customers.values():
                    if customer.has_checking_account():
                        active_status = customer.checking.is_active
                        overdraft = customer.checking.overdraft_count
                    elif customer.has_savings_account():
                        active_status = customer.savings.is_active
                        overdraft = customer.savings.overdraft_count
                    else:
                        active_status = True
                        overdraft = 0

                    checking_val = customer.checking.balance if customer.has_checking_account() else False
                    savings_val = customer.savings.balance if customer.has_savings_account() else False

                    writer.writerow([
                        customer.account_id,
                        customer.first_name,
                        customer.last_name,
                        customer.password,
                        checking_val,
                        savings_val,
                        active_status,
                        overdraft
                    ])
        except Exception as e:
            print(f"Error saving data: {e}")
#////////////////////////////////////////////////////////////////////////////////////////////////////////create_customer
    def create_customer(self, first_name, last_name, password, has_checking=True, has_savings=False):
        existing_ids = [int(id) for id in self.customers.keys() if id.isdigit()]
        account_id = str(max(existing_ids + [10000]) + 1) if existing_ids else "10001"

        checking_balance = 0 if has_checking else False
        savings_balance = 0 if has_savings else False

        customer = Customer(
            account_id, first_name, last_name, password,
            checking_balance, savings_balance
        )

        self.customers[account_id] = customer
        self.save_data()

        return account_id

    def get_customer(self, account_id):
        return self.customers.get(account_id)

    def authenticate(self, account_id, password):
        customer = self.get_customer(account_id)
        if customer and customer.validate_password(password):
            return customer
        return None

    def transfer_between_accounts(self, customer, from_account, to_account, amount):
        if from_account == "checking" and to_account == "savings":
            if not customer.has_checking_account():
                return False, "No checking account"
            if not customer.has_savings_account():
                return False, "No savings account"
                
            success, message = customer.checking.withdraw(amount, f"Transfer to savings")
            if success:
                customer.savings.deposit(amount, f"Transfer from checking")
                self.save_data()
            return success, message
            
        elif from_account == "savings" and to_account == "checking":
            if not customer.has_savings_account():
                return False, "No savings account"
            if not customer.has_checking_account():
                return False, "No checking account"
                
            success, message = customer.savings.withdraw(amount, f"Transfer to checking")
            if success:
                customer.checking.deposit(amount, f"Transfer from savings")
                self.save_data()
            return success, message
        else:
            return False, "Invalid transfer operation"
#///////////////////////////////////////////////////////////////////////////////////////////////////////transfer_to_customer
    def transfer_to_customer(self, from_customer, from_account, to_account_id, to_account_type, amount):
        to_customer = self.get_customer(to_account_id)
        if not to_customer:
            return False, "Recipient account not found"

        if to_account_type == "checking" and not to_customer.has_checking_account():
            return False, "Recipient doesn't have a checking account"
        if to_account_type == "savings" and not to_customer.has_savings_account():
            return False, "Recipient doesn't have a savings account"

        description = f"Transfer to {to_customer.get_full_name()} ({to_account_type})"

        if from_account == "checking":
            if not from_customer.has_checking_account():
                return False, "You don't have a checking account"
            success, message = from_customer.checking.withdraw(amount, description)
        else:
            if not from_customer.has_savings_account():
                return False, "You don't have a savings account"
            success, message = from_customer.savings.withdraw(amount, description)

        if not success:
            return False, message

        if to_account_type == "checking":
            to_customer.checking.deposit(amount, f"Transfer from {from_customer.get_full_name()}")
        else:
            to_customer.savings.deposit(amount, f"Transfer from {from_customer.get_full_name()}")

        self.save_data()
        return True, f"Transferred ${amount:.2f} to {to_customer.get_full_name()}'s {to_account_type} account"
#////////////////////////////////////////////////////////////////////////////////////////////////////////////////display_menu
def display_menu():
    print(colored("\n=== ACME BANKING SYSTEM ===", attrs=["bold"]))
    print("1. Create New Account")
    print("2. Login")
    print("3. Exit")
    return input("Please select an option: ")
#//////////////////////////////////////////////////////////////////////////////////////////////////////////////display_customer_menu
def display_customer_menu(customer):
    print(colored(f"\n=== WELCOME, {customer.get_full_name().upper()} ===",  attrs=["bold"]))
    print("1. Check Balance")
    print("2. Deposit Money")
    print("3. Withdraw Money")
    print("4. Transfer Between My Accounts")
    print("5. Transfer to Another Customer")
    print("6. View Transaction History")
    print("7. View Transaction Details")
    print("8. Logout")
    return input("Please select an option: ")

def print_transaction_history(transactions):
    if not transactions:
        print("No transactions found.")
        return

    print("\nTransaction History:")
    print("-" * 80)
    for i, transaction in enumerate(transactions, 1):
        print(f"{i}. {transaction['date']} - {transaction['type'].upper()}: ${transaction['amount']:.2f}")
        if 'fee' in transaction:
            print(f"   Fee: ${transaction['fee']:.2f}")
        print(f"   Description: {transaction['description']}")
        print(f"   Balance After: ${transaction['balance_after']:.2f}")
        if transaction.get('overdraft', False):
            print(colored("   OVERDRAFT TRANSACTION", "red"))
        print("-" * 80)

def print_transaction_details(transaction):
    if not transaction:
        print("Transaction not found.")
        return

    print("\nTransaction Details:")
    print("-" * 40)
    for key, value in transaction.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    print("-" * 40)

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(script_dir, "bank.csv")

    bank = Bank(data_file)

    while True:
        choice = display_menu()

        if choice == "1":
            #////////////////////////////////////////////////////////////////////////////////// Create new account
            print(colored("\n--- CREATE NEW ACCOUNT ---"))
            first_name = input("First Name: ")
            last_name = input("Last Name: ")
            password = input("Password: ")

            print("Account Types:")
            print("1. Checking Only")
            print("2. Savings Only")
            print("3. Both Checking and Savings")
            acc_type = input("Select account type (1-3): ")

            has_checking = acc_type in ["1", "3"]
            has_savings = acc_type in ["2", "3"]

            account_id = bank.create_customer(first_name, last_name, password, has_checking, has_savings)
            print(colored(f"Account created successfully! Your account ID is: {account_id}"))

        elif choice == "2":
            # /////////////////////////////////////////////////////////////////////////////////////////////////Login
            print(colored("\n--- LOGIN ---"))
            account_id = input("Account ID: ")
            password = input("Password: ")

            customer = bank.authenticate(account_id, password)
            if customer:
                print(colored(f"Login successful! Welcome, {customer.get_full_name()}"))

                while True:
                    cust_choice = display_customer_menu(customer)

                    if cust_choice == "1":
                        # ///////////////////////////////////////////////////////////////////////////////Check Balance
                        print(colored("\n--- ACCOUNT BALANCES ---"))
                        if customer.has_checking_account():
                            status = colored("ACTIVE") if customer.checking.is_active else colored("DEACTIVATED")
                            print(f"Checking: ${customer.checking.balance:.2f} [{status}]")
                            print(f"   Overdraft count: {customer.checking.overdraft_count}")
                        else:
                            print("Checking: No account")

                        if customer.has_savings_account():
                            status = colored("ACTIVE") if customer.savings.is_active else colored("DEACTIVATED")
                            print(f"Savings: ${customer.savings.balance:.2f} [{status}]")
                            print(f"   Overdraft count: {customer.savings.overdraft_count}")
                        else:
                            print("Savings: No account")

                    elif cust_choice == "2":
                        #////////////////////////////////////////////////////////////////////////////// Deposit Money
                        print(colored("\n--- DEPOSIT MONEY ---"))
                        account_type = input("Account type (checking/savings) ").lower()
                        try:
                            amount = float(input("Amount: $"))
                        except ValueError:
                            print(colored("Invalid amount"))
                            continue

                        if account_type == "checking" and customer.has_checking_account():
                            success, message = customer.checking.deposit(amount)
                        elif account_type == "savings" and customer.has_savings_account():
                            success, message = customer.savings.deposit(amount)
                        else:
                            print(colored("Invalid account type or account not available"))
                            continue

                        if success:
                            print(colored(message))
                            bank.save_data()
                        else:
                            print(colored(message))

                    elif cust_choice == "3":
                        #//////////////////////////////////////////////////////////////////////////////// Withdraw Money
                        print(colored("\n--- WITHDRAW MONEY ---"))
                        account_type = input("Account type (checking/savings): ").lower()
                        try:
                            amount = float(input("Amount: $"))
                        except ValueError:
                            print(colored("Invalid amount"))
                            continue

                        if account_type == "checking" and customer.has_checking_account():
                            success, message = customer.checking.withdraw(amount)
                        elif account_type == "savings" and customer.has_savings_account():
                            success, message = customer.savings.withdraw(amount)
                        else:
                            print(colored("Invalid account type or account not available"))
                            continue

                        if success:
                            print(colored(message ))
                            bank.save_data()
                        else:
                            print(colored(message))

                    elif cust_choice == "4":
                        # ////////////////////////////////////////////////////////////////////////Transfer Between Accounts
                        print(colored("\n--- TRANSFER BETWEEN ACCOUNTS ---"))
                        from_account = input("From account (checking/savings): ").lower()
                        to_account = input("To account (checking/savings): ").lower()
                        try:
                            amount = float(input("Amount: $"))
                        except ValueError:
                            print(colored("Invalid amount"))
                            continue

                        success, message = bank.transfer_between_accounts(customer, from_account, to_account, amount)
                        if success:
                            print(colored(message))
                        else:
                            print(colored(message))

                    elif cust_choice == "5":
                        # ////////////////////////////////////////////////////////////////////////Transfer to Another Customer
                        print(colored("\n--- TRANSFER TO ANOTHER CUSTOMER ---"))
                        from_account = input("From your account (checking/savings): ").lower()
                        to_account_id = input("Recipient account")
                        
if __name__ == "__main__":
    main()