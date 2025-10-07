import requests
import time
import csv
from io import StringIO

def fetch_with_retry(url, headers, max_retries=5):
    """
    Fetch data from URL with retry logic for network errors
    
    Args:
        url: URL to fetch
        headers: Request headers
        max_retries: Maximum number of retry attempts
        
    Returns:
        Response object
    """
    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            print(f"    Attempt {attempt + 1}/{max_retries} failed: {str(e)[:100]}")
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff: 1, 2, 4, 8, 16 seconds
                print(f"    Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                continue
            else:
                print(f"    ✗ Max retries reached for {url}")
                raise


def fetch_clients(base_url, api_key):
    """
    Fetch clients data from CSV endpoint
    
    Args:
        base_url: Base API URL
        api_key: API authentication key
        
    Returns:
        List of client dictionaries
    """
    headers = {'Authorization': f'Bearer {api_key}'}
    url = f"{base_url}/download/clients.csv"
    
    print(f"\n  Fetching clients from API...")
    
    try:
        response = fetch_with_retry(url, headers)
        
        # Parse CSV
        csv_reader = csv.DictReader(StringIO(response.text))
        clients = list(csv_reader)
        
        print(f"  ✓ Fetched {len(clients)} client records")
        
        return clients
        
    except Exception as e:
        print(f"  ✗ Error fetching clients: {e}")
        raise


def fetch_accounts(base_url, api_key):
    """
    Fetch accounts data from CSV endpoint
    
    Args:
        base_url: Base API URL
        api_key: API authentication key
        
    Returns:
        List of account dictionaries
    """
    headers = {'Authorization': f'Bearer {api_key}'}
    url = f"{base_url}/download/accounts.csv"
    
    print(f"  Fetching accounts from API...")
    
    try:
        response = fetch_with_retry(url, headers)
        
        # Parse CSV
        csv_reader = csv.DictReader(StringIO(response.text))
        accounts = list(csv_reader)
        
        print(f"  ✓ Fetched {len(accounts)} account records")
        
        return accounts
        
    except Exception as e:
        print(f"  ✗ Error fetching accounts: {e}")
        raise


def fetch_transactions(base_url, api_key):
    """
    Fetch all transactions from paginated JSON endpoint
    
    Args:
        base_url: Base API URL
        api_key: API authentication key
        
    Returns:
        List of transaction dictionaries
    """
    headers = {'Authorization': f'Bearer {api_key}'}
    all_transactions = []
    page = 0
    
    print(f"  Fetching transactions from API (paginated)...")
    
    while True:
        url = f"{base_url}/transactions?page={page}"
        
        try:
            response = fetch_with_retry(url, headers)
            data = response.json()
            
            # Empty page means we've reached the end
            if not data or len(data) == 0:
                print(f"  ✓ Reached end of transactions at page {page}")
                break
            
            all_transactions.extend(data)
            print(f"    Page {page}: {len(data)} transactions (Total: {len(all_transactions)})")
            page += 1
            
        except Exception as e:
            print(f"  ✗ Error fetching transactions page {page}: {e}")
            # Don't break on error, we might have partial data
            break
    
    print(f"  ✓ Fetched {len(all_transactions)} transaction records total")

    if all_transactions:
        print("\n  DEBUG - First 5 transactions from API:")
        for i, txn in enumerate(all_transactions[:5]):
            print(f"    {i+1}. ID={txn.get('transaction_id')}, type={txn.get('type')}, amount={txn.get('amount')}")
    
    return all_transactions


def fetch_all_data(base_url, api_key):
    """
    Fetch all data from the API
    
    Args:
        base_url: Base API URL
        api_key: API authentication key
        
    Returns:
        Dictionary with clients, accounts, and transactions
    """
    print("\n" + "="*60)
    print("EXTRACTING DATA FROM API")
    print("="*60)
    
    try:
        clients = fetch_clients(base_url, api_key)
        accounts = fetch_accounts(base_url, api_key)
        transactions = fetch_transactions(base_url, api_key)
        
        print("\n✓ Data extraction completed")
        print(f"  Raw Clients: {len(clients)}")
        print(f"  Raw Accounts: {len(accounts)}")
        print(f"  Raw Transactions: {len(transactions)}")
        
        # IMPORTANT: Return the dictionary
        return {
            'clients': clients,
            'accounts': accounts,
            'transactions': transactions
        }
        
    except Exception as e:
        print(f"\n✗ Error during data extraction: {e}")
        raise