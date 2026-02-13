from services.extensions import db

class Ticket(db.Model):
    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True)

    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    ticket_type_id = db.Column(db.Integer, db.ForeignKey("ticket_types.id"), nullable=False)

    ticket_code = db.Column(db.String(120), unique=True, nullable=False)

    # Optional: store where QR is saved, or store the encoded data
    qr_path = db.Column(db.String(255), nullable=True)
    qr_data = db.Column(db.Text, nullable=True)

    # ISSUED, CANCELLED, USED
    status = db.Column(db.String(20), nullable=False, default="ISSUED")

    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )
    deleted_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    order = db.relationship("Order", back_populates="tickets")
    ticket_type = db.relationship("TicketType", back_populates="tickets")

    check_in = db.relationship(
        "CheckIn",
        uselist=False,
        back_populates="ticket",
        cascade="all, delete-orphan",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "order_id": self.order_id,
            "ticket_type_id": self.ticket_type_id,
            "ticket_code": self.ticket_code,
            "qr_path": self.qr_path,
            "qr_data": self.qr_data,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }

