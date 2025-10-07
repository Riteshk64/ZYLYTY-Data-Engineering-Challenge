def create_tables(connection):
    """
    Create all required database tables
    Drops existing tables to ensure clean slate
    """
    cursor = connection.cursor()
    
    print("\nCreating database tables...")
    
    try:
        # Drop existing tables in reverse order (due to foreign keys)
        print("  - Dropping existing tables if they exist...")
        cursor.execute("DROP TABLE IF EXISTS transactions")
        cursor.execute("DROP TABLE IF EXISTS accounts")
        cursor.execute("DROP TABLE IF EXISTS clients")
        
        # Create clients table
        print("  - Creating clients table...")
        cursor.execute("""
            CREATE TABLE clients (
                client_id VARCHAR(50) PRIMARY KEY,
                client_name TEXT NOT NULL,
                client_email TEXT NOT NULL,
                client_birth_date DATE
            )
        """)
        
        # Create accounts table
        print("  - Creating accounts table...")
        cursor.execute("""
            CREATE TABLE accounts (
                account_id BIGINT PRIMARY KEY,
                client_id VARCHAR(50) NOT NULL,
                FOREIGN KEY (client_id) REFERENCES clients(client_id)
            )
        """)
        
        # Create transactions table
        print("  - Creating transactions table...")
        cursor.execute("""
            CREATE TABLE transactions (
                transaction_id BIGINT PRIMARY KEY,
                timestamp TIMESTAMP NOT NULL,
                account_id BIGINT NOT NULL,
                amount DECIMAL(15,2) NOT NULL,
                type BOOLEAN NOT NULL,
                medium VARCHAR(20) NOT NULL,
                FOREIGN KEY (account_id) REFERENCES accounts(account_id)
            )
        """)
        
        connection.commit()
        print("✓ All tables created successfully\n")
        
    except Exception as e:
        print(f"✗ Error creating tables: {e}")
        raise
    finally:
        cursor.close()


def create_views(connection):
    """
    Create all required SQL views
    """
    cursor = connection.cursor()
    
    print("\nCreating database views...")
    
    try:
        # Drop existing views if they exist
        cursor.execute("DROP VIEW IF EXISTS high_transaction_accounts")
        cursor.execute("DROP VIEW IF EXISTS customer_transaction_balances")
        cursor.execute("DROP VIEW IF EXISTS account_credit_debit_totals")
        
        # View 1: account_credit_debit_totals
        print("  - Creating account_credit_debit_totals view...")
        cursor.execute("""
            CREATE VIEW account_credit_debit_totals AS
            SELECT 
                a.account_id,
                a.client_id,
                COALESCE(SUM(CASE WHEN t.type = FALSE THEN t.amount ELSE 0 END), 0) AS total_credited,
                COALESCE(SUM(CASE WHEN t.type = TRUE THEN t.amount ELSE 0 END), 0) AS total_debited
            FROM accounts a
            INNER JOIN clients c ON a.client_id = c.client_id
            LEFT JOIN transactions t ON a.account_id = t.account_id
            WHERE c.client_email LIKE '%.net'
            GROUP BY a.account_id, a.client_id
            HAVING COUNT(t.transaction_id) > 0
            ORDER BY a.account_id, a.client_id
        """)
        
# View 2: customer_transaction_balances
        print("  - Creating customer_transaction_balances view...")
        cursor.execute("""
            CREATE VIEW customer_transaction_balances AS
            WITH customer_transactions AS (
                SELECT 
                    t.transaction_id,
                    t.timestamp,
                    c.client_id,
                    c.client_email,
                    t.amount,
                    t.type,
                    t.medium
                FROM transactions t
                INNER JOIN accounts a ON t.account_id = a.account_id
                INNER JOIN clients c ON a.client_id = c.client_id
            )
            SELECT 
                transaction_id,
                timestamp,
                client_email,
                amount,
                medium,
                SUM(CASE WHEN type = FALSE THEN amount ELSE -amount END) 
                    OVER (PARTITION BY client_id ORDER BY timestamp, transaction_id) AS balance
            FROM customer_transactions
            ORDER BY timestamp, transaction_id
            """)
              
        # View 3: high_transaction_accounts
        print("  - Creating high_transaction_accounts view...")
        cursor.execute("""
            CREATE VIEW high_transaction_accounts AS
            SELECT 
                DATE(timestamp) AS date,
                account_id,
                COUNT(*) AS transaction_count
            FROM transactions
            GROUP BY DATE(timestamp), account_id
            HAVING COUNT(*) > 2
            ORDER BY date, account_id
        """)
        
        connection.commit()
        print("✓ All views created successfully\n")
        
    except Exception as e:
        print(f"✗ Error creating views: {e}")
        raise
    finally:
        cursor.close()