import sqlite3
import logging

# Setup logging to file
logging.basicConfig(
    filename="transaction.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Initialize DB connection (persistent DB file)
conn = sqlite3.connect("bank_demo.db")
cursor = conn.cursor()

# Create accounts table if not exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY,
    name TEXT,
    balance INTEGER
)
""")

# Reset accounts table for demo
cursor.execute("DELETE FROM accounts")
cursor.executemany("INSERT INTO accounts (name, balance) VALUES (?, ?)", [
    ("Alice", 1000),
    ("Bob", 500)
])
conn.commit()


def show_balances():
    cursor.execute("SELECT id, name, balance FROM accounts")
    rows = cursor.fetchall()
    for row in rows:
        logging.info(f"Account {row[1]} (ID {row[0]}): Balance = {row[2]}")


def transfer_money(from_id, to_id, amount, simulate_error=True):
    try:
        logging.info(f"Starting transfer ammount {amount} from Account id {from_id} to {to_id} ")

        # Start transaction
        conn.execute("BEGIN")

        # Check sender balance
        cursor.execute("SELECT balance FROM accounts WHERE id = ?", (from_id,))
        sender_balance = cursor.fetchone()[0]

        if sender_balance < amount:
            raise ValueError(f"Insufficient balance in Account {from_id}! Current balance = {sender_balance}")

        # Deduct money from sender
        cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, from_id))
        logging.info(f"Deducted {amount} from Account {from_id}")

        # Simulate error mid-way if requested
        if simulate_error:
            raise Exception("Simulated error during transaction!")

        # Credit money to receiver
        cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, to_id))
        logging.info(f"Added {amount} to Account {to_id}")

        # Commit transaction
        conn.commit()
        logging.info("Transaction committed successfully")

    except Exception as e:
        logging.error(f"Error occurred: {e}. Rolling back transaction...")
        conn.rollback()
        logging.info("Rollback complete. No partial changes applied.")


# Initial balances
logging.info("Initial Balances:")
show_balances()

# Perform transfer with intentional error
transfer_money(1, 2, 200, simulate_error=True)

# Balances after rollback due to simulated error
logging.info("Balances after rollback (simulated error):")
show_balances()

# Try insufficient balance transfer
transfer_money(2, 1, 2000, simulate_error=False)

# Balances after insufficient balance attempt
logging.info("Balances after insufficient balance attempt:")
show_balances()

# Successful transfer (no errors)
transfer_money(1, 2, 300, simulate_error=False)

# Balances after successful transfer
logging.info("Balances after successful transfer:")
show_balances()


# Close DB
conn.close()
