from services.extensions import db      

class TicketType(db.Model):
    __tablename__ = "ticket_types"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)

    name = db.Column(db.String(100), nullable=False)  # Regular / VIP etc
    price = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    capacity = db.Column(db.Integer, nullable=False, default=0)

    # Optional optimization; you can also compute sold by counting issued tickets
    sold_count = db.Column(db.Integer, nullable=False, default=0)

    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )
    deleted_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    event = db.relationship("Event", back_populates="ticket_types")
    order_items = db.relationship(
        "OrderItem",
        back_populates="ticket_type",
        cascade="all, delete-orphan",
    )
    tickets = db.relationship(
        "Ticket",
        back_populates="ticket_type",
        cascade="all, delete-orphan",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "event_id": self.event_id,
            "name": self.name,
            "price": float(self.price) if self.price is not None else None,
            "capacity": self.capacity,
            "sold_count": self.sold_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }
