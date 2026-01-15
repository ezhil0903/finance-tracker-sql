import mysql.connector
from datetime import date

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="ezhil1509",
    database="finance_tracker"
)

cursor = db.cursor(dictionary=True)

# USER_OPERATIONS

def add_user(name, email):
    try:
        cursor.execute(
            "INSERT INTO users (name, email) VALUES (%s,%s)",
            (name, email)
        )
        db.commit()
        print("✅ User added successfully")
    except Exception as e:
        print("❌ Error:", e)

# ACCOUNT OPERATIONS

def create_account(user_id, account_type, balance):
    cursor.execute(
        "INSERT INTO accounts (user_id, account_type, balance) VALUES (%s,%s,%s)",
        (user_id, account_type, balance)
    )
    db.commit()
    print("✅ Account created")

# ADD TRANSACTION

def add_transaction(account_id, category_id, amount, txn_type):
    try:
        cursor.execute(
            """INSERT INTO transactions 
               (account_id, category_id, amount, txn_date, txn_type)
               VALUES (%s,%s,%s,%s,%s)""",
            (account_id, category_id, amount, date.today(), txn_type)
        )

        # update balance
        if txn_type == 'Credit':
            cursor.execute(
                "UPDATE accounts SET balance = balance + %s WHERE account_id=%s",
                (amount, account_id)
            )
        else:
            cursor.execute(
                "UPDATE accounts SET balance = balance - %s WHERE account_id=%s",
                (amount, account_id)
            )

        db.commit()
        print("✅ Transaction added")

    except Exception as e:
        print("❌ Transaction failed:", e)


# ACCOUNT SUMMARY

def account_summary():
    cursor.execute("""
        SELECT a.account_id, u.name, a.account_type, a.balance
        FROM accounts a
        JOIN users u ON a.user_id = u.user_id
    """)
    for row in cursor.fetchall():
        print(row)


# MONTHLY EXPENSE ANALYTICS

def monthly_expense(month, year):
    cursor.execute("""
        SELECT c.category_name, SUM(t.amount) AS total
        FROM transactions t
        JOIN categories c ON t.category_id = c.category_id
        WHERE c.type='Expense'
        AND MONTH(t.txn_date)=%s
        AND YEAR(t.txn_date)=%s
        GROUP BY c.category_name
    """, (month, year))

    print("\n📊 Monthly Expense Report")
    for row in cursor.fetchall():
        print(row)


# CATEGORY BUDGET CHECK

def budget_exceed():
    cursor.execute("""
        SELECT c.category_name, SUM(t.amount) AS spent, b.limit_amount
        FROM transactions t
        JOIN categories c ON t.category_id = c.category_id
        JOIN budgets b ON c.category_id = b.category_id
        GROUP BY c.category_name, b.limit_amount
        HAVING SUM(t.amount) > b.limit_amount
    """)

    print("\n⚠️ Budget Exceeded Categories")
    for row in cursor.fetchall():
        print(row)


# USER FINANCIAL DASHBOARD

def financial_dashboard():
    cursor.execute("SELECT * FROM user_financial_summary")
    print("\n📈 Financial Dashboard")
    for row in cursor.fetchall():
        print(row)


# STORED PROCEDURE CAL

def get_user_expense(user_id):
    cursor.callproc("get_user_expense", [user_id])
    for result in cursor.stored_results():
        for row in result.fetchall():
            print(row)


# CLI MENU

while True:
    print("""
1. Add User
2. Create Account
3. Add Transaction
4. Account Summary
5. Monthly Expense Report
6. Budget Exceed Report
7. Financial Dashboard
8. User Total Expense
9. Exit
""")

    choice = int(input("Enter choice: "))

    if choice == 1:
        add_user(input("Name: "), input("Email: "))

    elif choice == 2:
        create_account(
            int(input("User ID: ")),
            input("Account Type (Bank/Cash/Card): "),
            float(input("Initial Balance: "))
        )

    elif choice == 3:
        add_transaction(
            int(input("Account ID: ")),
            int(input("Category ID: ")),
            float(input("Amount: ")),
            input("Type (Credit/Debit): ")
        )

    elif choice == 4:
        account_summary()

    elif choice == 5:
        monthly_expense(
            int(input("Month: ")),
            int(input("Year: "))
        )

    elif choice == 6:
        budget_exceed()

    elif choice == 7:
        financial_dashboard()

    elif choice == 8:
        get_user_expense(int(input("User ID: ")))

    else:
        print("👋 Exiting...")
        break

