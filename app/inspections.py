from datetime import date

from flask import Blueprint, g, request
from sqlalchemy.exc import SQLAlchemyError

from .auth import jwt_required
from .errors import error_response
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
        response, status_code = error_response(
            "UNAUTHORIZED",
            "user account is unavailable",
            401
        )
        return response, status_code, {"WWW-Authenticate": "Bearer"}

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be a JSON object",
            400
        )

    allowed_fields = {
        "claim_number",
        "property_address",
        "inspection_date"
    }

    details = {}

    for field in sorted(set(data) - allowed_fields):
        details[field] = "Field is not supported"

    claim_number = data.get("claim_number")
    property_address = data.get("property_address")
    inspection_date = data.get("inspection_date")

    if "claim_number" not in data:
        details["claim_number"] = "Claim number is required"
    elif not isinstance(claim_number, str) or not 1 <= len(claim_number.strip()) <= 100:
        details["claim_number"] = "Must be a string between 1 and 100 characters"

    if "property_address" not in data:
        details["property_address"] = "Property address is required"
    elif not isinstance(property_address, str) or not 1 <= len(property_address.strip()) <= 255:
        details["property_address"] = "Must be a string between 1 and 255 characters"

    if "inspection_date" not in data:
        details["inspection_date"] = "Inspection date is required"
    else:
        try:
            parsed_date = date.fromisoformat(inspection_date)

            if parsed_date.isoformat() != inspection_date:
                raise ValueError

        except (ValueError, TypeError):
            details["inspection_date"] = "Must use YYYY-MM-DD format"

    if details:
        return error_response(
            "VALIDATION_ERROR",
            "Request validation failed",
            400,
            details=details
        )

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
        response, status_code = error_response(
            "UNAUTHORIZED",
            "user account is unavailable",
            401
        )
        return response, status_code, {"WWW-Authenticate": "Bearer"}

    details = {}

    try:
        page = int(request.args.get("page", "1"))

        if page <= 0:
            raise ValueError

    except (ValueError, TypeError):
        details["page"] = "Must be a positive integer"

    try:
        per_page = int(request.args.get("per_page", "20"))

        if not 1 <= per_page <= 50:
            raise ValueError

    except (ValueError, TypeError):
        details["per_page"] = "Must be an integer between 1 and 50"

    if details:
        return error_response(
            "VALIDATION_ERROR",
            "Request validation failed",
            400,
            details=details
        )

    offset = (page - 1) * per_page

    if offset > 2**63 - 1:
        return error_response(
            "VALIDATION_ERROR",
            "Request validation failed",
            400,
            details={"page": "Requested page is too large"}
        )

    total = db.session.scalar(
        db.select(db.func.count(Inspection.id))
        .where(Inspection.user_id == g.user_id)
    )

    pages = (total + per_page - 1) // per_page


    inspections = db.session.scalars(
        db.select(Inspection)
        .where(Inspection.user_id == g.user_id)
        .order_by(Inspection.id)
        .limit(per_page)
        .offset(offset)
    ).all()

    items = [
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
    ]

    return {
        "items": items,
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages
    }, 200


@inspections_bp.get("/<int:inspection_id>")
@jwt_required
def get_inspection(inspection_id):
    user = db.session.get(User, g.user_id)

    if user is None:
        response, status_code = error_response(
            "UNAUTHORIZED",
            "user account is unavailable",
            401
        )
        return response, status_code, {"WWW-Authenticate": "Bearer"}


    inspection = db.session.get(Inspection, inspection_id)

    if inspection is None:
        return error_response(
            "NOT_FOUND",
            "Inspection not found",
            404
        )

    if inspection.user_id != g.user_id:
        return error_response(
            "FORBIDDEN",
            "Access denied",
            403
        )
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
        response, status_code = error_response(
            "UNAUTHORIZED",
            "user account is unavailable",
            401
        )
        return response, status_code, {"WWW-Authenticate": "Bearer"}

    inspection = db.session.get(Inspection, inspection_id)

    if inspection is None:
        return error_response(
            "NOT_FOUND",
            "Inspection not found",
            404
        )

    if inspection.user_id != g.user_id:
        return error_response(
            "FORBIDDEN",
            "Access denied",
            403
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be a non-empty JSON object",
            400
        )

    allowed_fields = {
        "property_address",
        "inspection_date"
    }

    details = {}
    updates = {}

    for field in sorted(set(data) - allowed_fields):
        details[field] = "Field is not supported"

    if "property_address" in data:
        address = data["property_address"]

        if not isinstance(address, str) or not 1 <= len(address.strip()) <= 255:
            details["property_address"] = "Must be a string between 1 and 255 characters"
        else:
            updates["property_address"] = address.strip()

    if "inspection_date" in data:
        try:
            parsed_date = date.fromisoformat(data["inspection_date"])

            if parsed_date.isoformat() != data["inspection_date"]:
                raise ValueError

            updates["inspection_date"] = parsed_date

        except (ValueError, TypeError):
            details["inspection_date"] = "Must use YYYY-MM-DD format"

    if details:
        return error_response(
            "VALIDATION_ERROR",
            "Request validation failed",
            400,
            details=details
        )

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
        response, status_code = error_response(
            "UNAUTHORIZED",
            "user account is unavailable",
            401
        )
        return response, status_code, {"WWW-Authenticate": "Bearer"}

    inspection = db.session.get(Inspection, inspection_id)

    if inspection is None:
        return error_response(
            "NOT_FOUND",
            "Inspection not found",
            404
        )

    if inspection.user_id != g.user_id:
        return error_response(
            "FORBIDDEN",
            "Access denied",
            403
        )

    try:
        db.session.delete(inspection)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return "", 204