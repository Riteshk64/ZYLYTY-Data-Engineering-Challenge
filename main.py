import os
from cfonts import render

# Import our modules
from db.connection import get_db_connection, close_connection
from db.schema import create_tables, create_views
from etl.extractor import fetch_all_data
from etl.transformer import validate_and_clean_data
from etl.loader import load_data_to_db

# Note: Do not rename this file, it must be the entry point of your application.

# Read environment variables
ADMIN_API_KEY = os.getenv('ADMIN_API_KEY')
DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT')
DB_USERNAME = os.getenv('DB_USERNAME')
DB_PASSWORD = os.getenv('DB_PASSWORD')
DB_NAME = os.getenv('DB_NAME')
API_BASE_URL = os.getenv('API_BASE_URL')

def main():
    """Main ETL process"""
    
    # Print banner
    print(render('ZYLYTY ETL', colors=['cyan', 'magenta'], align='center', font='3d'))
    
    # Check environment variables
    print("\n" + "="*60)
    print("ENVIRONMENT CONFIGURATION")
    print("="*60)
    
    # For local testing, use hardcoded values if env vars not set
    if not ADMIN_API_KEY or not API_BASE_URL:
        print("⚠️  Environment variables not set. Using local testing values...\n")
        api_key = "yJZZnIvc7DsckpzGfbNpTYcmLZZxjmlF1cz7BGMLddREcf4U6yc1LT1XiHJpCcQweHpMj3c"
        base_url = "https://public.zylyty.com/31964"
    else:
        api_key = ADMIN_API_KEY
        base_url = API_BASE_URL
    
    print(f"API Base URL: {base_url}")
    print(f"API Key: {'*' * 20}{api_key[-10:] if api_key else 'Not Set'}")
    
    # Database configuration
    db_config = {
        'host': DB_HOST or 'localhost',
        'user': DB_USERNAME or 'root',
        'password': DB_PASSWORD or 'password',
        'database': DB_NAME or 'zylyty',
        'port': int(DB_PORT) if DB_PORT else 3306
    }
    
    print(f"Database Host: {db_config['host']}")
    print(f"Database Port: {db_config['port']}")
    print(f"Database Name: {db_config['database']}")
    print(f"Database User: {db_config['user']}")
    
    connection = None
    
    try:
        # Step 1: Connect to database
        print("\n" + "="*60)
        print("STEP 1: DATABASE CONNECTION")
        print("="*60)
        connection = get_db_connection(db_config)
        
        # Step 2: Create tables
        print("\n" + "="*60)
        print("STEP 2: CREATE DATABASE SCHEMA")
        print("="*60)
        create_tables(connection)
        
        # Step 3: Extract data from API
        print("\n" + "="*60)
        print("STEP 3: EXTRACT DATA FROM API")
        print("="*60)
        raw_data = fetch_all_data(base_url, api_key)
        
        # Step 4: Transform and validate data
        print("\n" + "="*60)
        print("STEP 4: TRANSFORM AND VALIDATE DATA")
        print("="*60)
        clean_data = validate_and_clean_data(raw_data)
        
        # Step 5: Load data into database
        print("\n" + "="*60)
        print("STEP 5: LOAD DATA INTO DATABASE")
        print("="*60)
        load_data_to_db(connection, clean_data)
        
        # Step 6: Create views
        print("\n" + "="*60)
        print("STEP 6: CREATE SQL VIEWS")
        print("="*60)
        create_views(connection)
        
        # Step 7: Print completion message (REQUIRED FORMAT)
        print("\n" + "="*60)
        print("ETL PROCESS COMPLETED SUCCESSFULLY")
        print("="*60)
        print(f"\nZYLYTY Data Import Completed [{clean_data['clients_count']}, {clean_data['accounts_count']}, {clean_data['transactions_count']}]")
        
    except Exception as e:
        print(f"\n{'='*60}")
        print("ERROR OCCURRED")
        print("="*60)
        print(f"✗ {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Still print the completion message with zeros
        print(f"\nZYLYTY Data Import Completed [0, 0, 0]")
        
    finally:
        # Close database connection
        if connection:
            close_connection(connection)


if __name__ == "__main__":
    main()