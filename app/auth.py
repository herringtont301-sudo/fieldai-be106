from functools import wraps

import jwt
from flask import Blueprint, current_app, g, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from .extensions import db
from .models import User


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _normalize_username(value):
    if not isinstance(value, str):
        return None

    username = value.strip()
    if not 3 <= len(username) <= 80:
        return None

    return username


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

    username = _normalize_username(username)
    if username is None:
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
    import datetime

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

    token_lifetime_minutes = current_app.config["JWT_ACCESS_TOKEN_MINUTES"]
    utc_now = datetime.datetime.utcnow().replace(tzinfo=datetime.timezone.utc)
    claims = {
        "sub": str(user.id),
        "role": user.role,
        "exp": utc_now + datetime.timedelta(minutes=token_lifetime_minutes),
    }
    signer = jwt.PyJWT(options={"enforce_minimum_key_length": True})
    access_token = signer.encode(
        claims, current_app.config["JWT_SECRET"], algorithm="HS256"
    )
    return {"access_token": access_token}, 200


def jwt_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        unauthorized = (
            {"code": "UNAUTHORIZED", "message": "valid bearer token required"},
            401,
            {"WWW-Authenticate": "Bearer"},
        )
        authorization = request.headers.get("Authorization", "").split()
        if len(authorization) != 2 or authorization[0].lower() != "bearer":
            return unauthorized

        try:
            claims = jwt.decode(
                authorization[1],
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"],
                options={"require": ["sub", "role", "exp"]},
            )
            user_id = int(claims["sub"])
        except (jwt.InvalidTokenError, TypeError, ValueError, OverflowError):
            return unauthorized

        if not 0 < user_id < 2**63:
            return unauthorized

        g.user_id = user_id
        return view(*args, **kwargs)

    return wrapped


@auth_bp.get("/profile")
@jwt_required
def profile():
    user = db.session.get(User, g.user_id)
    if user is None:
        return (
            {"code": "UNAUTHORIZED", "message": "user account is unavailable"},
            401,
            {"WWW-Authenticate": "Bearer"},
        )
    return {"id": user.id, "username": user.username}, 200


@auth_bp.patch("/profile")
@jwt_required
def update_profile():
    user = db.session.get(User, g.user_id)
    if user is None:
        return (
            {"code": "UNAUTHORIZED", "message": "user account is unavailable"},
            401,
            {"WWW-Authenticate": "Bearer"},
        )

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {"username"}:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must contain only username",
        }, 400

    username = _normalize_username(data["username"])
    if username is None:
        return {
            "code": "VALIDATION_ERROR",
            "message": "username must be a string between 3 and 80 characters",
        }, 400

    username_query = db.select(User.id).where(
        User.username == username, User.id != g.user_id
    )
    duplicate_response = {
        "code": "USERNAME_TAKEN",
        "message": "username is already in use",
    }, 409

    if db.session.scalar(username_query) is not None:
        return duplicate_response

    user.username = username
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if db.session.scalar(username_query) is not None:
            return duplicate_response
        raise

    return {"id": user.id, "username": user.username}, 200

@auth_bp.get("/admin")
@jwt_required
def admin_check():
    user = db.session.get(User, g.user_id)
    if user is None:
        return (
            {"code": "UNAUTHORIZED", "message": "user account is unavailable"},
            401,
            {"WWW-Authenticate": "Bearer"},
        )

    if user.role != "admin":
        return {"code": "FORBIDDEN", "message": "admin access required"}, 403

    return {"message": "admin access granted"}, 200