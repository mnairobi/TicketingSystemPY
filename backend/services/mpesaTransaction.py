# services/mpesa_transaction_service.py

from models.mpesaTransaction import MpesaTransaction
from models.payment import Payment
from services.extensions import db
from services.order import OrderService
from services.ticket import TicketService


class MpesaTransactionService:
    @staticmethod
    def _extract_callback_metadata(stk_callback: dict):
        """
        Safaricom sends success metadata under:
        Body.stkCallback.CallbackMetadata.Item = [{Name, Value}, ...]
        """
        meta = {}
        cbm = stk_callback.get("CallbackMetadata") or {}
        items = cbm.get("Item") or []

        for item in items:
            name = item.get("Name")
            if name and "Value" in item:
                meta[name] = item["Value"]

        return meta

    @staticmethod
    def handle_callback_payload(payload: dict):
        """
        Pass the raw callback JSON from Safaricom here.
        This method parses it, then calls record_callback(...) for DB updates + ticket issuing.
        """
        try:
            stk = payload["Body"]["stkCallback"]
        except Exception:
            return {"error": "Invalid callback payload format", "payload": payload}, 400

        checkout_request_id = stk.get("CheckoutRequestID")
        result_code = stk.get("ResultCode")
        result_desc = stk.get("ResultDesc")

        meta = MpesaTransactionService._extract_callback_metadata(stk)

        receipt = meta.get("MpesaReceiptNumber")
        trx_date = meta.get("TransactionDate")

        return MpesaTransactionService.record_callback(
            checkout_request_id=checkout_request_id,
            result_code=result_code,
            result_desc=result_desc,
            receipt_number=receipt,
            transaction_date=str(trx_date) if trx_date else None,
            raw_payload=payload,
        )

    @staticmethod
    def record_callback(
        checkout_request_id,
        result_code,
        result_desc=None,
        receipt_number=None,
        transaction_date=None,
        raw_payload=None,
    ):
        """
        Idempotent update:
        - Finds MpesaTransaction by CheckoutRequestID
        - Updates txn fields
        - Updates Payment + Order status
        - Issues tickets on success
        - Sends ticket email on success
        - Releases reservation on failure (if not already paid)
        """
        if not checkout_request_id:
            return {"error": "Missing CheckoutRequestID"}, 400

        txn = MpesaTransaction.query.filter_by(CheckoutRequestID=checkout_request_id).first()
        if not txn:
            return {"error": "Transaction not found for CheckoutRequestID"}, 404

        payment = Payment.query.get(txn.payment_id)
        if not payment:
            return {"error": "Payment not found for transaction"}, 404

        # ---- Idempotency guard (callback may come multiple times) ----
        if payment.status == "SUCCESS" and payment.order.status == "PAID":
            txn.raw_payload = raw_payload
            db.session.commit()
            return {"message": "Already processed (PAID)", "order_id": payment.order_id}, 200

        # Update txn fields
        txn.ResultCode = int(result_code) if result_code is not None else None
        txn.ResultDesc = result_desc
        txn.MpesaReceiptNumber = receipt_number
        txn.TransactionDate = transaction_date
        txn.raw_payload = raw_payload

        # ---- Success ----
        if int(result_code) == 0:
            payment.status = "SUCCESS"
            payment.order.status = "PAID"
            db.session.commit()

            # Issue tickets after payment confirmation
            TicketService.issue_tickets_for_order(payment.order_id)

            # Send tickets via email (do NOT break the flow if email fails)
            try:
                from services.email import EmailService
                EmailService.send_tickets_email(payment.order_id)
            except Exception as e:
                # Keep payment successful even if email fails
                return {
                    "message": "Payment confirmed, tickets issued (email failed)",
                    "order_id": payment.order_id,
                    "email_error": str(e)
                }, 200

            return {
                "message": "Payment confirmed, tickets issued and emailed",
                "order_id": payment.order_id
            }, 200

        # ---- Failure ----
        payment.status = "FAILED"
        db.session.commit()

        # Release reserved tickets only if order is not PAID
        if payment.order.status != "PAID":
            OrderService.release_reservation(payment.order_id, new_status="FAILED")

        return {"message": "Payment failed, reservation released", "order_id": payment.order_id}, 200