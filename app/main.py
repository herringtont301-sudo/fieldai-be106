from flask import Blueprint, jsonify, current_app


main_bp = Blueprint("main", __name__)


@main_bp.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@main_bp.get("/api/info")
def app_info():
    return jsonify({
        "name": current_app.config["APP_NAME"],
        "slug": current_app.config["APP_SLUG"],
        "tagline": current_app.config["APP_TAGLINE"],
    }), 200