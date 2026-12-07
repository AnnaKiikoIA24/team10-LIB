import os
import sys
from pathlib import Path

import jwt

# Додаємо корінь api/ до sys.path для імпорту модулів застосунку
API_DIR = Path(__file__).resolve().parent.parent
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

os.environ.setdefault("SECRET_KEY", "ci-test-secret-key-min-32-bytes-long")
os.environ.setdefault("REFRESH_KEY", "ci-test-refresh-key-min-32-bytes-long")
os.environ.setdefault("ALGORITHM", "HS256")

from main import app  # noqa: E402
from routers.user_token import (  # noqa: E402
    create_access_token,
    get_password_hash,
    verify_password,
)


def test_app_routes_registered():
    """Перевіряє, що основні маршрути API зареєстровані у FastAPI."""
    paths = {route.path for route in app.routes}
    assert "/" in paths
    assert "/api/books" in paths
    assert "/api/catalogs" in paths
    assert "/api/auth/login" in paths
    assert "/api/users" in paths


def test_password_hashing_and_verification():
    """Перевіряє коректність хешування пароля та його верифікації."""
    raw_password = "StrongPassword123!"
    hashed = get_password_hash(raw_password)

    assert hashed != raw_password
    assert verify_password(raw_password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_create_access_token_valid_jwt():
    """Перевіряє генерацію та декодування JWT access-токена."""
    token_obj = create_access_token("reader@example.com")
    assert token_obj.token_type == "bearer"

    payload = jwt.decode(
        token_obj.access_token,
        os.environ["SECRET_KEY"],
        algorithms=[os.environ["ALGORITHM"]],
    )
    assert payload["sub"] == "reader@example.com"
    assert "exp" in payload
