import re
from datetime import datetime

def is_valid_email(email):
    """
    Validate email format
    
    Args:
        email: Email string to validate
        
    Returns:
        Boolean indicating if email is valid
    """
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, str(email)) is not None


def is_valid_date(date_str):
    """
    Validate date format (YYYY-MM-DD)
    
    Args:
        date_str: Date string to validate
        
    Returns:
        Boolean indicating if date is valid
    """
    if not date_str:
        return True  # Allow null dates
    try:
        datetime.strptime(str(date_str), '%Y-%m-%d')
        return True
    except:
        return False


def is_valid_timestamp(ts_str):
    """
    Validate timestamp format (YYYY-MM-DD HH:MM:SS)
    
    Args:
        ts_str: Timestamp string to validate
        
    Returns:
        Boolean indicating if timestamp is valid
    """
    if not ts_str:
        return False
    try:
        # Try multiple timestamp formats
        for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S.%f']:
            try:
                datetime.strptime(str(ts_str), fmt)
                return True
            except:
                continue
        return False
    except:
        return False


def is_valid_amount(amount):
    """
    Validate transaction amount
    
    Args:
        amount: Amount to validate
        
    Returns:
        Boolean indicating if amount is valid
    """
    try:
        amt = float(amount)
        return amt >= 0  # Amount should be non-negative
    except:
        return False