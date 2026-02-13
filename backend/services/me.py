from models.order import Order
from models.payment import Payment
from models.mpesaTransaction import MpesaTransaction
from services.extensions import db


def normalize_phone(phone: str | None):
    if not phone:
        return None
    return str(phone).replace("+", "").replace(" ", "").strip()


class MeService:

    @staticmethod
    def list_my_orders(user_id):
        orders = (
            Order.query
            .filter_by(user_id=user_id)
            .order_by(Order.created_at.desc())
            .all()
        )
        return {"orders": [o.to_dict() for o in orders]}, 200


    @staticmethod
    def list_my_orders(user_id):
        orders = (
            Order.query
            .filter_by(user_id=user_id)
            .order_by(Order.created_at.desc())
            .all()
        )

        orders_out = []
        for o in orders:
            items = []
            for item in o.items:  # relationship Order.items (OrderItem)
                tt = item.ticket_type  # relationship OrderItem.ticket_type
                items.append({
                    "ticket_type_id": item.ticket_type_id,
                    "ticket_type_name": tt.name if tt else None,
                    "quantity": item.quantity,
                    "unit_price": float(item.unit_price),
                    "line_total": float(item.line_total),
                })

            od = o.to_dict()
            od["items"] = items
            orders_out.append(od)

        return {"orders": orders_out}, 200

    @staticmethod
    def claim_order(user_id, order_id, phone=None, email=None, mpesa_receipt_number=None):
        order = Order.query.get(order_id)
        if not order:
            return {"error": "Order not found"}, 404

        # already claimed by this user
        if order.user_id == user_id:
            return {"message": "Order already claimed", "order": order.to_dict()}, 200

        # claimed by someone else
        if order.user_id is not None and order.user_id != user_id:
            return {"error": "Order already claimed by another account"}, 409

        if order.status != "PAID":
            return {"error": f"Only PAID orders can be claimed. Current status: {order.status}"}, 400

        # Verify ownership: phone/email must match (at least one)
        order_phone = normalize_phone(order.customer_phone)
        input_phone = normalize_phone(phone)

        phone_ok = input_phone and order_phone and input_phone == order_phone
        email_ok = email and order.customer_email and email.lower().strip() == order.customer_email.lower().strip()

        if not (phone_ok or email_ok):
            return {"error": "Phone/email does not match order details"}, 400

        # Verify mpesa receipt number matches this order
        payment = Payment.query.filter_by(order_id=order.id, method="MPESA").order_by(Payment.created_at.desc()).first()
        if not payment:
            return {"error": "No payment record found for this order"}, 400

        txn = MpesaTransaction.query.filter_by(payment_id=payment.id).first()
        if not txn or not txn.MpesaReceiptNumber:
            return {"error": "No M-Pesa receipt found for this order"}, 400

        if str(txn.MpesaReceiptNumber).strip() != str(mpesa_receipt_number).strip():
            return {"error": "Invalid M-Pesa receipt number"}, 400

        # Claim it
        order.user_id = user_id
        db.session.commit()

        return {"message": "Order claimed successfully", "order": order.to_dict()}, 200
