from services.extensions import db

class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)

    method = db.Column(db.String(20), nullable=False, default="MPESA")  # MPESA
    status = db.Column(db.String(20), nullable=False, default="INITIATED")  # INITIATED/SUCCESS/FAILED

    amount = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    phone = db.Column(db.String(20), nullable=False)

    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )
    deleted_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    order = db.relationship("Order", back_populates="payments")
    mpesa_transaction = db.relationship(
        "MpesaTransaction",
        uselist=False,
        back_populates="payment",
        cascade="all, delete-orphan",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "order_id": self.order_id,
            "method": self.method,
            "status": self.status,
            "amount": float(self.amount) if self.amount is not None else None,
            "phone": self.phone,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }

