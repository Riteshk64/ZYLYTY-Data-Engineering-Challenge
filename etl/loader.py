def load_data_to_db(connection, clean_data):
    """
    Load cleaned data into the database
    
    Args:
        connection: MySQL database connection
        clean_data: Dictionary with cleaned clients, accounts, and transactions
    """
    print("\n" + "="*60)
    print("LOADING DATA INTO DATABASE")
    print("="*60)
    
    cursor = connection.cursor()
    
    try:
        # Load clients
        print("\n  Loading clients...")
        clients = clean_data['clients']
        for i, client in enumerate(clients):
            cursor.execute("""
                INSERT INTO clients (client_id, client_name, client_email, client_birth_date)
                VALUES (%s, %s, %s, %s)
            """, (
                client['client_id'],
                client['client_name'],
                client['client_email'],
                client['client_birth_date']
            ))
            
            if (i + 1) % 50 == 0:
                print(f"    Loaded {i + 1}/{len(clients)} clients...")
        
        connection.commit()
        print(f"  ✓ Loaded {len(clients)} clients")
        
        # Load accounts
        print("\n  Loading accounts...")
        accounts = clean_data['accounts']
        for i, account in enumerate(accounts):
            cursor.execute("""
                INSERT INTO accounts (account_id, client_id)
                VALUES (%s, %s)
            """, (
                account['account_id'],
                account['client_id']
            ))
            
            if (i + 1) % 50 == 0:
                print(f"    Loaded {i + 1}/{len(accounts)} accounts...")
        
        connection.commit()
        print(f"  ✓ Loaded {len(accounts)} accounts")
        
        # Load transactions
        print("\n  Loading transactions...")
        transactions = clean_data['transactions']
        batch_size = 500
        
        for i, txn in enumerate(transactions):
            cursor.execute("""
                INSERT INTO transactions (transaction_id, timestamp, account_id, amount, type, medium)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                txn['transaction_id'],
                txn['timestamp'],
                txn['account_id'],
                txn['amount'],
                txn['type'],
                txn['medium']
            ))
            
            # Commit in batches for better performance
            if (i + 1) % batch_size == 0:
                connection.commit()
                print(f"    Loaded {i + 1}/{len(transactions)} transactions...")
        
        connection.commit()
        print(f"  ✓ Loaded {len(transactions)} transactions")
        
        print("\n✓ All data loaded successfully")
        
    except Exception as e:
        connection.rollback()
        print(f"\n✗ Error loading data: {e}")
        raise
    finally:
        cursor.close()