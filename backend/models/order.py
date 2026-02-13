from services.extensions import db

class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)

    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)

    # Optional: if a logged-in user purchases
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    # If no attendee account, store customer details here
    customer_name = db.Column(db.String(150), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    customer_email = db.Column(db.String(120), nullable=True)

    # PENDING_PAYMENT, PAID, FAILED, CANCELLED, EXPIRED
    status = db.Column(db.String(30), nullable=False, default="PENDING_PAYMENT")

    total_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0)

    # If you reserve tickets for a short time before payment completes
    expires_at = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )
    deleted_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    event = db.relationship("Event", back_populates="orders")
    buyer = db.relationship("User", back_populates="orders", foreign_keys=[user_id])

    items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
    )
    payments = db.relationship(
        "Payment",
        back_populates="order",
        cascade="all, delete-orphan",
    )
    tickets = db.relationship(
        "Ticket",
        back_populates="order",
        cascade="all, delete-orphan",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "event_id": self.event_id,
            "user_id": self.user_id,
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "customer_email": self.customer_email,
            "status": self.status,
            "total_amount": float(self.total_amount) if self.total_amount is not None else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }

