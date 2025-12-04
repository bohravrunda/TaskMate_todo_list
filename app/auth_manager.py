# app/auth_manager.py

from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token
from .database import mongo

bcrypt = Bcrypt()

def register_user(username, password):
    if not username or not password:
        return {"error": "Username and password required"}, 400

    if mongo.db.users.find_one({"username": username}):
        return {"error": "User already exists"}, 400

    hashed = bcrypt.generate_password_hash(password).decode("utf-8")
    mongo.db.users.insert_one({"username": username, "password": hashed})
    return {"message": "User registered successfully"}, 201


def login_user(username, password):
    if not username or not password:
        return {"error": "Username and password required"}, 400

    user = mongo.db.users.find_one({"username": username})
    if not user or not bcrypt.check_password_hash(user["password"], password):
        return {"error": "Invalid credentials"}, 401

    token = create_access_token(identity=username)
    return {"token": token, "username": username}, 200
