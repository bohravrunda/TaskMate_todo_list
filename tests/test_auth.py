# tests/test_auth.py

import pytest
from app.main import create_app
from app.auth_manager import register_user, login_user

@pytest.fixture
def app():
    app = create_app(testing=True)
    return app

from app.database import mongo

def test_register_user(app):
    # Clean previous test user
    mongo.db.users.delete_one({"username": "testuser"})

    data, status = register_user("testuser", "1234")
    assert status == 201


def test_login_user(app):
    # Register first
    register_user("loginuser", "abcd")

    # Correct login
    data, status = login_user("loginuser", "abcd")
    assert status == 200
    assert "token" in data

    # Wrong password
    data, status = login_user("loginuser", "wrong")
    assert status == 401
