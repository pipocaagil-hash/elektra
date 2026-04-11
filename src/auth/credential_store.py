"""
Credential Store Module

Handles loading and saving user credentials from/to a JSON file.
"""

import json
import os
import bcrypt
from typing import Dict, List, Optional

CREDENTIALS_FILE = "data/credentials/users.json"
DEFAULT_USERS = [
    {
        "username": "admin",
        "password_hash": None,  # Will be generated
        "role": "admin"
    },
    {
        "username": "user",
        "password_hash": None,  # Will be generated
        "role": "user"
    }
]


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))


def initialize_credentials(default_password: str = "password123") -> List[Dict]:
    """
    Initialize credentials file with default users.
    
    Args:
        default_password: Password to use for default accounts
    
    Returns:
        List of user dictionaries
    """
    users = []
    for user in DEFAULT_USERS:
        user_copy = user.copy()
        user_copy["password_hash"] = hash_password(default_password)
        users.append(user_copy)
    
    save_credentials(users)
    return users


def load_credentials() -> List[Dict]:
    """
    Load credentials from JSON file.
    
    Returns:
        List of user dictionaries with username, password_hash, and role
    
    Raises:
        FileNotFoundError: If credentials file doesn't exist
    """
    with open(CREDENTIALS_FILE, 'r') as f:
        return json.load(f)


def save_credentials(users: List[Dict]) -> None:
    """
    Save credentials to JSON file.
    
    Args:
        users: List of user dictionaries
    """
    with open(CREDENTIALS_FILE, 'w') as f:
        json.dump(users, f, indent=2)


def get_user_by_username(username: str) -> Optional[Dict]:
    """
    Get a user by username.
    
    Args:
        username: The username to search for
    
    Returns:
        User dictionary or None if not found
    """
    try:
        users = load_credentials()
        for user in users:
            if user["username"] == username:
                return user
        return None
    except FileNotFoundError:
        return None


def authenticate_user(username: str, password: str) -> Optional[Dict]:
    """
    Authenticate a user with username and password.
    
    Args:
        username: The username
        password: The plaintext password
    
    Returns:
        User dictionary if authentication successful, None otherwise
    """
    user = get_user_by_username(username)
    if user is None:
        return None
    
    # Check if user is active
    if not user.get('active', True):
        return None
    
    if verify_password(password, user["password_hash"]):
        return user
    
    return None


def ensure_credentials_exist(default_password: str = "password123") -> None:
    """Create credentials file if it doesn't exist."""
    if not os.path.exists(CREDENTIALS_FILE):
        initialize_credentials(default_password)