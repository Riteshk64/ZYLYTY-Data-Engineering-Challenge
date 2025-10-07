from utils.validators import is_valid_email, is_valid_date, is_valid_timestamp, is_valid_amount

def validate_and_clean_data(raw_data):
    """
    Validate and clean all data, removing duplicates and invalid records
    
    Args:
        raw_data: Dictionary with raw clients, accounts, and transactions
        
    Returns:
        Dictionary with cleaned data and counts
    """
    print("\n" + "="*60)
    print("TRANSFORMING AND VALIDATING DATA")
    print("="*60)
    
    # Clean each dataset
    clean_clients = clean_clients_data(raw_data['clients'])
    clean_accounts = clean_accounts_data(raw_data['accounts'], clean_clients)
    clean_transactions = clean_transactions_data(raw_data['transactions'], clean_accounts)
    
    print("\n✓ Data transformation completed")
    print(f"  Valid Clients: {len(clean_clients)}")
    print(f"  Valid Accounts: {len(clean_accounts)}")
    print(f"  Valid Transactions: {len(clean_transactions)}")
    
    return {
        'clients': clean_clients,
        'accounts': clean_accounts,
        'transactions': clean_transactions,
        'clients_count': len(clean_clients),
        'accounts_count': len(clean_accounts),
        'transactions_count': len(clean_transactions)
    }


def clean_clients_data(clients):
    """
    Clean and validate clients data
    - Remove duplicates
    - Validate required fields
    - Validate email format
    """
    print("\n  Cleaning clients data...")
    
    seen_ids = set()
    clean_clients = []
    duplicates = 0
    invalid = 0
    
    for client in clients:
        client_id = str(client.get('client_id', '')).strip()
        
        # Check for duplicate
        if client_id in seen_ids:
            duplicates += 1
            continue
        
        # Validate required fields
        if not client_id:
            invalid += 1
            continue
            
        client_name = str(client.get('client_name', '')).strip()
        if not client_name:
            invalid += 1
            continue
        
        client_email = str(client.get('client_email', '')).strip()
        if not is_valid_email(client_email):
            invalid += 1
            continue
        
        # Validate birth date (optional field)
        birth_date = str(client.get('client_birth_date', '')).strip()
        if birth_date and not is_valid_date(birth_date):
            birth_date = None  # Set to None if invalid
        
        if not birth_date:
            birth_date = None
        
        # Add to clean list
        seen_ids.add(client_id)
        clean_clients.append({
            'client_id': client_id,
            'client_name': client_name,
            'client_email': client_email,
            'client_birth_date': birth_date
        })
    
    print(f"    Raw: {len(clients)}, Valid: {len(clean_clients)}, Duplicates: {duplicates}, Invalid: {invalid}")
    
    return clean_clients


def clean_accounts_data(accounts, valid_clients):
    """
    Clean and validate accounts data
    - Remove duplicates
    - Validate required fields
    - Ensure client_id exists in valid clients
    """
    print("  Cleaning accounts data...")
    
    valid_client_ids = {c['client_id'] for c in valid_clients}
    seen_ids = set()
    clean_accounts = []
    duplicates = 0
    invalid = 0
    orphaned = 0
    
    for account in accounts:
        account_id = str(account.get('account_id', '')).strip()
        
        # Check for duplicate
        if account_id in seen_ids:
            duplicates += 1
            continue
        
        # Validate required fields
        if not account_id:
            invalid += 1
            continue
        
        client_id = str(account.get('client_id', '')).strip()
        if not client_id:
            invalid += 1
            continue
        
        # Check if client exists
        if client_id not in valid_client_ids:
            orphaned += 1
            continue
        
        # Add to clean list
        seen_ids.add(account_id)
        clean_accounts.append({
            'account_id': account_id,
            'client_id': client_id
        })
    
    print(f"    Raw: {len(accounts)}, Valid: {len(clean_accounts)}, Duplicates: {duplicates}, Invalid: {invalid}, Orphaned: {orphaned}")
    
    return clean_accounts


def clean_transactions_data(transactions, valid_accounts):
    """
    Clean and validate transactions data
    - Remove duplicates
    - Validate required fields
    - Ensure account_id exists in valid accounts
    - Validate amount, timestamp, etc.
    """
    print("  Cleaning transactions data...")
    
    valid_account_ids = {str(a['account_id']) for a in valid_accounts}
    seen_ids = set()
    clean_transactions = []
    duplicates = 0
    invalid = 0
    orphaned = 0
    
    for txn in transactions:
        txn_id = str(txn.get('transaction_id', '')).strip()
        
        # Check for duplicate
        if txn_id in seen_ids:
            duplicates += 1
            continue
        
        # Validate required fields
        if not txn_id:
            invalid += 1
            continue
        
        # Validate timestamp
        timestamp = txn.get('timestamp')
        if not timestamp or not is_valid_timestamp(str(timestamp)):
            invalid += 1
            continue
        
        # Validate account_id
        account_id = str(txn.get('account_id', '')).strip()
        if not account_id or account_id not in valid_account_ids:
            orphaned += 1
            continue
        
        # Validate amount
        amount = txn.get('amount')
        if amount is None or not is_valid_amount(amount):
            invalid += 1
            continue
        
        # Get type - FIXED: Handle string "true"/"false" and boolean True/False
        txn_type_raw = txn.get('type')
        if txn_type_raw is None:
            invalid += 1
            continue
        
        # Convert to boolean properly
        if isinstance(txn_type_raw, bool):
            txn_type = txn_type_raw
        elif isinstance(txn_type_raw, str):
            txn_type = txn_type_raw.lower() == 'true'
        else:
            txn_type = bool(txn_type_raw)
        
        # Validate medium
        medium = str(txn.get('medium', '')).strip()
        if not medium:
            invalid += 1
            continue
        
        # Add to clean list
        seen_ids.add(txn_id)
        clean_transactions.append({
            'transaction_id': txn_id,
            'timestamp': timestamp,
            'account_id': account_id,
            'amount': float(amount),
            'type': txn_type,  # Now correctly converted
            'medium': medium
        })
    
    print(f"    Raw: {len(transactions)}, Valid: {len(clean_transactions)}, Duplicates: {duplicates}, Invalid: {invalid}, Orphaned: {orphaned}")
    
    # DEBUG: Check type distribution
    type_true = sum(1 for t in clean_transactions if t['type'])
    type_false = sum(1 for t in clean_transactions if not t['type'])
    print(f"    Type distribution: TRUE={type_true}, FALSE={type_false}")
    
    # DEBUG: Show first 5 cleaned transactions
    print("  DEBUG - First 5 cleaned transactions:")
    for i, txn in enumerate(clean_transactions[:5]):
        print(f"    {i+1}. ID={txn['transaction_id']}, type={txn['type']}, amount={txn['amount']}")
    
    return clean_transactions