# models/ticketing_models.py
from services.extensions import db


class User(db.Model):
    """
    Users who can log into the system (ADMIN, STAFF).
    Attendees can buy tickets without an account, unless you decide otherwise.
    """
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    # Optional but recommended for ticketing (useful for M-Pesa + contact)
    phone = db.Column(db.String(20), unique=True, nullable=True)

    password = db.Column(db.String(200), nullable=False)

    # ADMIN, STAFF, ATTENDEE (if you later support attendee accounts)
    role = db.Column(db.String(20), default="ATTENDEE")
    online_status = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )
    deleted_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    # A staff user can perform many check-ins
    checkins = db.relationship(
        "CheckIn",
        back_populates="staff",
        cascade="all, delete-orphan",
        foreign_keys="CheckIn.checked_in_by",
    )

    # Optional: if you allow logged-in users to place orders
    orders = db.relationship(
        "Order",
        back_populates="buyer",
        cascade="all, delete-orphan",
        foreign_keys="Order.user_id",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "phone": self.phone,
            "role": self.role,
            "online_status": self.online_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }












