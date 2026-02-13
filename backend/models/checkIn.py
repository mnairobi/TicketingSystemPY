from services.extensions import db  

class CheckIn(db.Model):
    __tablename__ = "checkins"
    __table_args__ = (
        db.UniqueConstraint("ticket_id", name="uq_checkins_ticket_id"),  # prevents double check-in record
    )

    id = db.Column(db.Integer, primary_key=True)

    ticket_id = db.Column(db.Integer, db.ForeignKey("tickets.id"), nullable=False)

    # STAFF user who checked in the ticket
    checked_in_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    checked_in_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    device_info = db.Column(db.String(255), nullable=True)

    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )
    deleted_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    ticket = db.relationship("Ticket", back_populates="check_in")
    staff = db.relationship("User", back_populates="checkins", foreign_keys=[checked_in_by])

    def to_dict(self):
        return {
            "id": self.id,
            "ticket_id": self.ticket_id,
            "checked_in_by": self.checked_in_by,
            "checked_in_at": self.checked_in_at.isoformat() if self.checked_in_at else None,
            "device_info": self.device_info,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }