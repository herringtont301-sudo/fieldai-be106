from flask import Blueprint, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from .extensions import db
from .models import User


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must be a JSON object",
        }, 400

    username = data.get("username")
    password = data.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Username and password are required and must be strings",
        }, 400

    username = username.strip()
    if not 3 <= len(username) <= 80:
        return {
            "code": "VALIDATION_ERROR",
            "message": "username must be between 3 and 80 characters",
        }, 400

    if not 15 <= len(password) <= 128:
        return {
            "code": "VALIDATION_ERROR",
            "message": "password must be between 15 and 128 characters",
        }, 400

    username_query = db.select(User.id).where(User.username == username)
    duplicate_response = {
        "code": "USERNAME_TAKEN",
        "message": "username is already in use",
    }, 409

    if db.session.scalar(username_query) is not None:
        return duplicate_response

    user = User(username=username, password_hash=generate_password_hash(password))
    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if db.session.scalar(username_query) is not None:
            return duplicate_response
        raise

    return {"id": user.id, "username": user.username}, 201

@auth_bp.post("/login")
def login():
    from datetime import datetime, timedelta, timezone

    import jwt
    from flask import current_app
    from werkzeug.security import check_password_hash

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must be a JSON object",
        }, 400

    username = data.get("username")
    password = data.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Username and password are required and must be strings",
        }, 400

    username = username.strip()
    if not username or not password:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Username and password are required",
        }, 400

    user = db.session.scalar(db.select(User).where(User.username == username))
    if user is None or not check_password_hash(user.password_hash, password):
        return {
            "code": "INVALID_CREDENTIALS",
            "message": "invalid username or password",
        }, 401

    claims = {
        "sub": str(user.id),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }
    signer = jwt.PyJWT(options={"enforce_minimum_key_length": True})
    access_token = signer.encode(
        claims, current_app.config["JWT_SECRET"], algorithm="HS256"
    )
    return {"access_token": access_token}, 200