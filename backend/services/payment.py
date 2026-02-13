# services/payment_service.py

from models.payment import Payment
from models.order import Order
from services.extensions import db
from services.mpesa import MpesaService  


class PaymentService:

    @staticmethod
    def create_mpesa_payment(order_id, phone=None):
        """
        Creates (or reuses) a Payment record for an order.
        Does NOT initiate STK push here; use initiate_mpesa_stk_push().
        """
        order = Order.query.get(order_id)
        if not order:
            return {"error": "Order not found"}, 404

        if order.status != "PENDING_PAYMENT":
            return {"error": f"Order is not payable. Status: {order.status}"}, 400

        pay_phone = phone or order.customer_phone
        if not pay_phone:
            return {"error": "Phone number is required for M-Pesa payment"}, 400

        # Optional (recommended): reuse an existing INITIATED payment to avoid duplicates
        existing = Payment.query.filter_by(order_id=order.id, method="MPESA", status="INITIATED").first()
        if existing:
            return {"message": "Payment already initiated", "payment": existing.to_dict()}, 200

        payment = Payment(
            order_id=order.id,
            method="MPESA",
            status="INITIATED",
            amount=order.total_amount,
            phone=pay_phone
        )
        db.session.add(payment)
        db.session.commit()

        return {"message": "Payment created", "payment": payment.to_dict()}, 201

    @staticmethod
    def initiate_mpesa_stk_push(payment_id, account_reference=None, transaction_desc="Event Tickets"):
        """
        Uses MpesaService to initiate STK Push and store MerchantRequestID/CheckoutRequestID
        in MpesaTransaction.
        """
        payment = Payment.query.get(payment_id)
        if not payment:
            return {"error": "Payment not found"}, 404

        if payment.method != "MPESA":
            return {"error": "Invalid payment method for STK push"}, 400

        if payment.status != "INITIATED":
            return {"error": f"Cannot initiate STK push. Payment status: {payment.status}"}, 400

        # Use order id as reference if not provided
        if not account_reference:
            account_reference = f"ORDER-{payment.order_id}"

        return MpesaService.initiate_stk_push_for_payment(
            payment_id=payment.id,
            account_reference=account_reference,
            transaction_desc=transaction_desc
        )

    @staticmethod
    def create_payment_and_stk_push(order_id, phone=None, account_reference=None, transaction_desc="Event Tickets"):
        """
        Convenience method:
        1) create/reuse payment
        2) initiate stk push
        """
        created_payload, created_code = PaymentService.create_mpesa_payment(order_id, phone=phone)
        if created_code not in (200, 201):
            return created_payload, created_code

        payment_id = created_payload["payment"]["id"]
        stk_payload, stk_code = PaymentService.initiate_mpesa_stk_push(
            payment_id,
            account_reference=account_reference,
            transaction_desc=transaction_desc
        )

        # Merge response
        if stk_code >= 400:
            return stk_payload, stk_code

        return {
            "message": "Payment initiated and STK Push sent",
            "payment": created_payload["payment"],
            "mpesa": stk_payload.get("mpesa"),
            "response": stk_payload.get("response"),
        }, 200

    @staticmethod
    def mark_payment_success(payment_id):
        """
        You typically don't call this manually; callback should set it.
        Kept for admin/manual reconciliation.
        """
        payment = Payment.query.get(payment_id)
        if not payment:
            return {"error": "Payment not found"}, 404

        payment.status = "SUCCESS"
        payment.order.status = "PAID"
        db.session.commit()

        return {"message": "Payment marked SUCCESS", "payment": payment.to_dict()}, 200

    @staticmethod
    def mark_payment_failed(payment_id):
        """
        You typically don't call this manually; callback should set it.
        Kept for admin/manual reconciliation.
        """
        payment = Payment.query.get(payment_id)
        if not payment:
            return {"error": "Payment not found"}, 404

        payment.status = "FAILED"
        db.session.commit()

        return {"message": "Payment marked FAILED", "payment": payment.to_dict()}, 200