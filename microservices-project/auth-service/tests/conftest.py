import os
import sys
from pathlib import Path

import pytest

AUTH_SERVICE_DIR = Path(__file__).resolve().parents[1]
if str(AUTH_SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(AUTH_SERVICE_DIR))

os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-unit-tests-32-chars")


@pytest.fixture()
def auth_service():
    from services.auth_service import AuthService
    from services.password_hasher import PasswordHasher
    return AuthService(PasswordHasher())
