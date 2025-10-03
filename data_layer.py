import sqlite3

class DatabaseManager:
    def __init__(self, db_name="invoices.db"):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.create_connection()

    def create_connection(self):
        try:
            self.conn = sqlite3.connect(self.db_name)
            self.cursor = self.conn.cursor()
            self.create_table()
        except sqlite3.Error as e:
            print(f"Error connecting to database: {e}")

    def create_table(self):
        try:
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT,
                address TEXT,
                invoice_number TEXT,
                date TEXT,
                debit REAL,
                credit REAL,
                unit_price REAL,
                quantity REAL,
                unit TEXT,
                description TEXT,
                description_end TEXT,
                iban TEXT,
                cart_number TEXT
            )
            ''')
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error creating table: {e}")

    def insert_invoice(self, customer_name, address, invoice_number, date, debit, credit, unit_price, quantity, unit, description, description_end, iban, cart_number ):
        try:
            self.cursor.execute('''
            INSERT INTO invoices ( customer_name, address, invoice_number, date, debit, credit, unit_price, quantity, unit, description, description_end, iban, cart_number)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', ( customer_name, address, invoice_number, date, debit, credit, unit_price, quantity, unit, description, description_end, iban, cart_number))
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error inserting invoice: {e}")

    def fetch_invoice_by_number(self, invoice_number):
        try:
            self.cursor.execute("SELECT * FROM invoices WHERE invoice_number = ?", (invoice_number,))
            results = self.cursor.fetchall()
            if not results:
                print(f"No invoice found with number: {invoice_number}")
            return results
        except sqlite3.Error as e:
            print(f"Error fetching invoice: {e}")
            return []

    def invoice_exists(self, invoice_number):
        try:
            self.cursor.execute("SELECT COUNT(*) FROM invoices WHERE invoice_number = ?", (invoice_number,))
            count = self.cursor.fetchone()[0]
            return count > 0
        except sqlite3.Error as e:
            print(f"Error checking invoice existence: {e}")
            return False

    def close_connection(self):
        if self.conn:
            self.conn.close()

    def __del__(self):
        self.close_connection()
