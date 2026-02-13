from flask_restful import Resource
from flask import request
from services.payment import PaymentService


class MpesaPaymentInitResource(Resource):
    """
    Creates payment + sends STK push (recommended endpoint for frontend).
    """
    def post(self):
        data = request.get_json()
        if not data:
            return {"message": "No input data provided"}, 400

        if "order_id" not in data:
            return {"message": "order_id is required"}, 400

        result, status = PaymentService.create_payment_and_stk_push(
            order_id=data["order_id"],
            phone=data.get("phone"),
            account_reference=data.get("account_reference"),
            transaction_desc=data.get("transaction_desc", "Event Tickets")
        )
        return result, status


class MpesaStkPushResource(Resource):
    """
    If you want a separate step: create payment first, then call stk push later.
    """
    def post(self, payment_id):
        data = request.get_json(silent=True) or {}
        result, status = PaymentService.initiate_mpesa_stk_push(
            payment_id=payment_id,
            account_reference=data.get("account_reference"),
            transaction_desc=data.get("transaction_desc", "Event Tickets")
        )
        return result, status