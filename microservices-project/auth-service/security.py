"""Legacy JWT helper kept for compatibility with the previous practical work.

The current authentication flow uses JwtService from jwt_service.py.
"""
from jwt_handler import ALGORITHM, SECRET_KEY, create_access_token

__all__ = ["ALGORITHM", "SECRET_KEY", "create_access_token"]
