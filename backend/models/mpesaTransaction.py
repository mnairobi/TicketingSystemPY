from services.extensions import db

class MpesaTransaction(db.Model):
    __tablename__ = "mpesa_transactions"
    __table_args__ = (
        db.UniqueConstraint("CheckoutRequestID", name="uq_mpesa_checkout_request_id"),
        db.UniqueConstraint("MpesaReceiptNumber", name="uq_mpesa_receipt_number"),
    )

    id = db.Column(db.Integer, primary_key=True)
    payment_id = db.Column(db.Integer, db.ForeignKey("payments.id"), nullable=False)

    MerchantRequestID = db.Column(db.String(100), nullable=True)
    CheckoutRequestID = db.Column(db.String(100), nullable=True)

    ResultCode = db.Column(db.Integer, nullable=True)
    ResultDesc = db.Column(db.String(255), nullable=True)

    MpesaReceiptNumber = db.Column(db.String(100), nullable=True)
    TransactionDate = db.Column(db.String(30), nullable=True)

    raw_payload = db.Column(db.JSON, nullable=True)

    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )
    deleted_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    payment = db.relationship("Payment", back_populates="mpesa_transaction")

    def to_dict(self):
        return {
            "id": self.id,
            "payment_id": self.payment_id,
            "MerchantRequestID": self.MerchantRequestID,
            "CheckoutRequestID": self.CheckoutRequestID,
            "ResultCode": self.ResultCode,
            "ResultDesc": self.ResultDesc,
            "MpesaReceiptNumber": self.MpesaReceiptNumber,
            "TransactionDate": self.TransactionDate,
            "raw_payload": self.raw_payload,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }

