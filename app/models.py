from .extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    role = db.Column(db.String(20), nullable=False, server_default="inspector")

    inspections = db.relationship(
        "Inspection",
        back_populates="user"
    )


class Inspection(db.Model):
    __tablename__ = "inspections"

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
    claim_number = db.Column(db.String(100), nullable=False)
    property_address = db.Column(db.String(255), nullable=False)
    inspection_date = db.Column(db.Date, nullable=False)
    status = db.Column(
        db.String(30),
        nullable=False,
        server_default="scheduled"
    )
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.now()
    )

    damage_type = db.Column(db.String(100), nullable=True)
    damage_description = db.Column(db.Text, nullable=True)
    inspection_notes = db.Column(db.Text, nullable=True)
    photos = db.Column(db.JSON, nullable=True)
    recommended_repairs = db.Column(db.JSON, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship(
        "User",
        back_populates="inspections"
    )