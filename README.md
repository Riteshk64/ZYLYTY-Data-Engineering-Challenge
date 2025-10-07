Financial Data ETL Pipeline
A Python-based ETL (Extract, Transform, Load) application that processes financial data from multiple sources and loads it into a MySQL database with analytical views.
Project Overview
This system:

Consumes financial data (clients, accounts, transactions) from a REST API
Validates and cleans the data
Loads it into a MySQL database
Creates SQL views for financial analysis

Prerequisites

Python 3.8+
MySQL 8.0+
Git

Environment Variables
The application requires the following environment variables:
VariableDescriptionADMIN_API_KEYSecret API key for Bearer token authenticationAPI_BASE_URLBase URL of the API (without trailing '/')DB_HOSTMySQL database hostnameDB_NAMEMySQL database nameDB_PORTMySQL database portDB_USERNAMEMySQL database usernameDB_PASSWORDMySQL database password
Installation

Clone the repository:

bashgit clone <your-repository-url>
cd <repository-name>

Create a virtual environment:

bashpython -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

Install dependencies:

bashpip install -r requirements.txt

Set up environment variables (see Configuration section below)

Configuration
Create a .env file in the project root (this file should NOT be committed to version control):
bashADMIN_API_KEY=your_api_key_here
API_BASE_URL=your_api_base_url
DB_HOST=localhost
DB_PORT=3306
DB_NAME=financial_db
DB_USERNAME=your_db_username
DB_PASSWORD=your_db_password
Security Note: Make sure .env is listed in your .gitignore file.
Usage
Run the application:
bashpython main.py
Expected Output
Upon successful completion, the application prints:
ZYLYTY Data Import Completed [A, B, C]
Where:

A = Number of valid client records imported
B = Number of valid account records imported
C = Number of valid transaction records imported

Example:
ZYLYTY Data Import Completed [100, 150, 20000]
Database Schema
Tables
clients

client_id (TEXT, PRIMARY KEY)
client_name (TEXT)
client_email (TEXT)
client_birth_date (DATE)

accounts

account_id (BIGINT, PRIMARY KEY)
client_id (TEXT, FOREIGN KEY)

transactions

transaction_id (BIGINT, PRIMARY KEY)
timestamp (TIMESTAMP)
account_id (BIGINT, FOREIGN KEY)
amount (DECIMAL)
type (BOOLEAN) - true for debit, false for credit
medium (TEXT) - card, online, or transfer

SQL Views
1. account_credit_debit_totals
Shows total credited and debited amounts for each account (clients with .net email domains only).
Columns:

account_id - Account identifier
client_id - Associated client identifier
total_credited - Total amount credited
total_debited - Total amount debited

Sorting: By account_id and client_id
2. customer_transaction_balances
Displays running balance for each customer across all transactions.
Columns:

transaction_id - Transaction identifier
timestamp - Transaction timestamp
client_email - Customer email
amount - Transaction amount
medium - Transaction medium
balance - Cumulative balance at transaction time

Sorting: By transaction timestamp
3. high_transaction_accounts
Identifies accounts with more than 2 transactions per day.
Columns:

date - Transaction date
account_id - Account identifier
transaction_count - Number of transactions on that date

Sorting: By date and account_id
Data Validation
The application automatically:

Removes duplicate records based on primary keys
Validates data integrity and type constraints
Handles API network errors with retry logic
Discards invalid transactions
Filters out accounts without transactions from views

API Endpoints
The application consumes data from three endpoints:

/download/clients.csv - Client information (CSV format)
/download/accounts.csv - Account information (CSV format)
/transactions?page=N - Paginated transaction data (JSON format)

Notes:

All endpoints require Bearer token authentication
Transaction type: true = debit, false = credit
API may throw random network errors (handled automatically)
Empty pages indicate end of paginated data

Error Handling

Network Errors: Automatic retry with exponential backoff
Invalid Data: Logged and discarded without stopping the import
Duplicates: Detected and removed based on primary keys
Missing References: Transactions with invalid account_id or client_id are filtered out
API Rate Limits: Handled with appropriate delays

Implementation Steps
Step 1: Database Initialization

Connects to MySQL database using environment variables
Creates database tables if they don't exist
Establishes foreign key relationships
Sets up proper indexes for performance

Step 2: Data Extraction

Downloads CSV files (clients, accounts) via API
Fetches paginated JSON transactions
Handles network failures with retry logic
Continues until all pages are retrieved

Step 3: Data Validation & Transformation

Validates data types and constraints
Removes duplicates based on primary keys
Filters invalid records (null values, wrong types)
Transforms data to match database schema

Step 4: Data Loading

Uses bulk insert operations for efficiency
Maintains referential integrity with foreign keys
Uses database transactions for consistency
Rolls back on errors to maintain data integrity

Step 5: View Creation

Creates three analytical SQL views
Implements complex aggregations and joins
Uses window functions for running balance calculations
Filters accounts without transactions

Project Structure
.
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (DO NOT COMMIT)
├── .gitignore             # Git ignore file
├── etl/
│   ├── __init__.py
│   ├── extractor.py       # API data extraction
│   ├── transformer.py     # Data validation & cleaning
│   └── loader.py          # Database loading
├── database/
│   ├── __init__.py
│   ├── connection.py      # MySQL connection manager
│   ├── schema.py          # Table creation
│   └── views.py           # SQL view definitions
├── utils/
│   ├── __init__.py
│   └── logger.py          # Logging utilities
└── README.md
Dependencies
Core dependencies in requirements.txt:
requests>=2.31.0
mysql-connector-python>=8.0.33
pandas>=2.0.0
python-dotenv>=1.0.0
Install with:
bashpip install -r requirements.txt
Performance Considerations

Bulk Operations: Uses batch inserts for better performance
Indexing: Primary keys and foreign keys are indexed
Connection Pooling: Reuses database connections
Transaction Management: Groups operations for atomicity
Pagination: Processes API data in manageable chunks

Git Best Practices
Important:

Keep commits under 1MB in size
Write meaningful commit messages
Commit frequently with logical changes
Never commit sensitive data (API keys, passwords, tokens)
Ensure .gitignore includes .env and other sensitive files

Example .gitignore:
.env
*.pyc
__pycache__/
venv/
.venv/
*.log
.DS_Store
Troubleshooting
Database Connection Issues

Verify MySQL 8.0+ is installed and running
Check credentials in .env file
Ensure database user has CREATE, INSERT, SELECT privileges
Test connection with: mysql -h <host> -P <port> -u <username> -p

API Connection Errors

Verify ADMIN_API_KEY is correct
Check API_BASE_URL format (no trailing slash)
Test API manually with curl or Postman
Review network/firewall settings

Import Failures

Check application logs for specific errors
Verify data format matches expected schema
Ensure sufficient database storage space
Review foreign key constraint violations

View Creation Errors

Ensure all tables are created successfully first
Check for syntax errors in SQL view definitions
Verify MySQL version is 8.0+

Testing
To verify the application works correctly:

Check the console output for the completion message
Connect to MySQL and verify table data:

sqlSELECT COUNT(*) FROM clients;
SELECT COUNT(*) FROM accounts;
SELECT COUNT(*) FROM transactions;

Test the views:

sqlSELECT * FROM account_credit_debit_totals LIMIT 10;
SELECT * FROM customer_transaction_balances LIMIT 10;
SELECT * FROM high_transaction_accounts LIMIT 10;
Security Best Practices

Never commit credentials to version control
Use environment variables for all sensitive configuration
Add .env to .gitignore immediately
Rotate API keys if accidentally exposed
Use strong database passwords
Limit database user privileges to only what's needed
Review commits before pushing to ensure no secrets are included
