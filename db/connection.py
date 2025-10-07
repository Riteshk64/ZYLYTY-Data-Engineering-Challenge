import mysql.connector
from mysql.connector import Error

def get_db_connection(config):
    """
    Create and return a MySQL database connection
    
    Args:
        config: Dictionary with connection parameters
        
    Returns:
        MySQL connection object
    """
    try:
        connection = mysql.connector.connect(
            host=config['host'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            port=config['port']
        )
        
        if connection.is_connected():
            print(f"✓ Successfully connected to MySQL database: {config['database']}")
            return connection
            
    except Error as e:
        print(f"✗ Error connecting to MySQL: {e}")
        raise

def close_connection(connection):
    """Close the database connection"""
    if connection and connection.is_connected():
        connection.close()
        print("✓ Database connection closed")