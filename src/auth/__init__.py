"""
Authentication module initialization.
"""

from .credential_store import (
    load_credentials,
    save_credentials,
    get_user_by_username,
    authenticate_user,
    ensure_credentials_exist,
    hash_password,
    verify_password
)

__all__ = [
    'load_credentials',
    'save_credentials', 
    'get_user_by_username',
    'authenticate_user',
    'ensure_credentials_exist',
    'hash_password',
    'verify_password'
]