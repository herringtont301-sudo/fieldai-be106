from datetime import date

from flask import Blueprint, g, request
from sqlalchemy.exc import SQLAlchemyError

from .auth import jwt_required
from .extensions import db
from .models import Inspection, User


inspections_bp = Blueprint(
    "inspections",
    __name__,
    url_prefix="/api/inspections"
)


@inspections_bp.post("")
@jwt_required
def create_inspection():
    user = db.session.get(User, g.user_id)

    if user is None:
        return (
            {
                "code": "UNAUTHORIZED",
                "message": "user account is unavailable"
            },
            401,
            {"WWW-Authenticate": "Bearer"}
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must be a JSON object"
        }, 400

    allowed_fields = {
        "claim_number",
        "property_address",
        "inspection_date"
    }

    if set(data) - allowed_fields:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request contains unsupported fields"
        }, 400

    claim_number = data.get("claim_number")
    property_address = data.get("property_address")
    inspection_date = data.get("inspection_date")

    if not isinstance(claim_number, str) or not 1 <= len(claim_number.strip()) <= 100:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Invalid claim number"
        }, 400

    if not isinstance(property_address, str) or not 1 <= len(property_address.strip()) <= 255:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Invalid property address"
        }, 400

    try:
        parsed_date = date.fromisoformat(inspection_date)

        if parsed_date.isoformat() != inspection_date:
            raise ValueError

    except (ValueError, TypeError):
        return {
            "code": "VALIDATION_ERROR",
            "message": "Inspection date must use YYYY-MM-DD format"
        }, 400

    inspection = Inspection(
        claim_number=claim_number.strip(),
        property_address=property_address.strip(),
        inspection_date=parsed_date
    )

    inspection.user_id = g.user_id

    db.session.add(inspection)

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return {
        "id": inspection.id,
        "user_id": inspection.user_id,
        "claim_number": inspection.claim_number,
        "property_address": inspection.property_address,
        "inspection_date": inspection.inspection_date.isoformat(),
        "status": inspection.status,
        "created_at": inspection.created_at.isoformat()
    }, 201

@inspections_bp.get("")
@jwt_required
def list_inspections():
    user = db.session.get(User, g.user_id)

    if user is None:
        return (
            {
                "code": "UNAUTHORIZED",
                "message": "user account is unavailable"
            },
            401,
            {"WWW-Authenticate": "Bearer"}
        )

    inspections = db.session.scalars(
        db.select(Inspection)
        .where(Inspection.user_id == g.user_id)
        .order_by(Inspection.id)
    ).all()

    return [
        {
            "id": inspection.id,
            "user_id": inspection.user_id,
            "claim_number": inspection.claim_number,
            "property_address": inspection.property_address,
            "inspection_date": inspection.inspection_date.isoformat(),
            "status": inspection.status,
            "created_at": inspection.created_at.isoformat()
        }
        for inspection in inspections
    ], 200


@inspections_bp.get("/<int:inspection_id>")
@jwt_required
def get_inspection(inspection_id):
    user = db.session.get(User, g.user_id)

    if user is None:
        return (
            {
                "code": "UNAUTHORIZED",
                "message": "user account is unavailable"
            },
            401,
            {"WWW-Authenticate": "Bearer"}
        )


    inspection = db.session.get(Inspection, inspection_id)

    if inspection is None:
        return {
            "code": "NOT_FOUND",
            "message": "Inspection not found"
        }, 404

    if inspection.user_id != g.user_id:
        return {
            "code": "FORBIDDEN",
            "message": "Access denied"
        }, 403
    return {
        "id": inspection.id,
        "user_id": inspection.user_id,
        "claim_number": inspection.claim_number,
        "property_address": inspection.property_address,
        "inspection_date": inspection.inspection_date.isoformat(),
        "status": inspection.status,
        "created_at": inspection.created_at.isoformat()
    }, 200

@inspections_bp.patch("/<int:inspection_id>")
@jwt_required
def update_inspection(inspection_id):
    user = db.session.get(User, g.user_id)

    if user is None:
        return (
            {
                "code": "UNAUTHORIZED",
                "message": "user account is unavailable"
            },
            401,
            {"WWW-Authenticate": "Bearer"}
        )

    inspection = db.session.get(Inspection, inspection_id)

    if inspection is None:
        return {
            "code": "NOT_FOUND",
            "message": "Inspection not found"
        }, 404

    if inspection.user_id != g.user_id:
        return {
            "code": "FORBIDDEN",
            "message": "Access denied"
        }, 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request body must be a non-empty JSON object"
        }, 400

    allowed_fields = {
        "property_address",
        "inspection_date"
    }

    if set(data) - allowed_fields:
        return {
            "code": "VALIDATION_ERROR",
            "message": "Request contains unsupported fields"
        }, 400

    updates = {}

    if "property_address" in data:
        address = data["property_address"]

        if not isinstance(address, str) or not 1 <= len(address.strip()) <= 255:
            return {
                "code": "VALIDATION_ERROR",
                "message": "Invalid property address"
            }, 400

        updates["property_address"] = address.strip()

    if "inspection_date" in data:
        try:
            parsed_date = date.fromisoformat(data["inspection_date"])

            if parsed_date.isoformat() != data["inspection_date"]:
                raise ValueError

        except (ValueError, TypeError):
            return {
                "code": "VALIDATION_ERROR",
                "message": "Inspection date must use YYYY-MM-DD format"
            }, 400

        updates["inspection_date"] = parsed_date

    for field, value in updates.items():
        setattr(inspection, field, value)

    inspection.updated_at = db.func.now()

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return {
        "id": inspection.id,
        "user_id": inspection.user_id,
        "claim_number": inspection.claim_number,
        "property_address": inspection.property_address,
        "inspection_date": inspection.inspection_date.isoformat(),
        "status": inspection.status,
        "created_at": inspection.created_at.isoformat()
    }, 200

@inspections_bp.delete("/<int:inspection_id>")
@jwt_required
def delete_inspection(inspection_id):
    user = db.session.get(User, g.user_id)

    if user is None:
        return (
            {
                "code": "UNAUTHORIZED",
                "message": "user account is unavailable"
            },
            401,
            {"WWW-Authenticate": "Bearer"}
        )

    inspection = db.session.get(Inspection, inspection_id)

    if inspection is None:
        return {
            "code": "NOT_FOUND",
            "message": "Inspection not found"
        }, 404

    if inspection.user_id != g.user_id:
        return {
            "code": "FORBIDDEN",
            "message": "Access denied"
        }, 403

    try:
        db.session.delete(inspection)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return "", 204