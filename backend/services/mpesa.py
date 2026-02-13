# services/mpesa_service.py
import os
import json
import base64
import logging
import requests
from datetime import datetime

from services.extensions import db
from models.payment import Payment
from models.mpesaTransaction import MpesaTransaction

logging.basicConfig(level=logging.INFO)


class MpesaService:
    @staticmethod
    def _base_url():
        # sandbox: https://sandbox.safaricom.co.ke
        # live:    https://api.safaricom.co.ke
        return os.getenv("MPESA_BASE_URL", "https://sandbox.safaricom.co.ke")

    @staticmethod
    def get_access_token():
        url = f"{MpesaService._base_url()}/oauth/v1/generate?grant_type=client_credentials"
        consumer_key = os.getenv("MPESA_CONSUMER_KEY")
        consumer_secret = os.getenv("MPESA_CONSUMER_SECRET")

        if not consumer_key or not consumer_secret:
            raise ValueError("Missing MPESA_CONSUMER_KEY or MPESA_CONSUMER_SECRET")

        r = requests.get(url, auth=(consumer_key, consumer_secret), timeout=30)
        r.raise_for_status()
        return r.json()["access_token"]

    @staticmethod
    def _stk_password(shortcode, passkey, timestamp):
        return base64.b64encode(f"{shortcode}{passkey}{timestamp}".encode()).decode()

    @staticmethod
    def initiate_stk_push_for_payment(payment_id, account_reference=None, transaction_desc="Ticket Payment"):
        """
        - Creates/updates MpesaTransaction row for this Payment
        - Returns Safaricom response JSON
        """
        payment = Payment.query.get(payment_id)
        if not payment:
            return {"error": "Payment not found"}, 404

        shortcode = os.getenv("MPESA_SHORTCODE")
        passkey = os.getenv("MPESA_PASSKEY")
        callback_url = os.getenv("MPESA_CALLBACK_URL")

        if not shortcode or not passkey or not callback_url:
            return {"error": "Missing MPESA_SHORTCODE/MPESA_PASSKEY/MPESA_CALLBACK_URL"}, 500

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password = MpesaService._stk_password(shortcode, passkey, timestamp)

        token = MpesaService.get_access_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

        # Use ORDER-ID as reference so it's easy to trace
        if not account_reference:
            account_reference = f"ORDER-{payment.order_id}"

        # Ensure numeric payload fields (Safaricom expects numbers)
        amount_int = int(float(payment.amount))
        phone_int = int(str(payment.phone).replace("+", "").strip())

        payload = {
            "BusinessShortCode": int(shortcode),
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",  # PayBill
            "Amount": amount_int,
            "PartyA": phone_int,
            "PartyB": int(shortcode),
            "PhoneNumber": phone_int,
            "CallBackURL": callback_url,
            "AccountReference": str(account_reference),
            "TransactionDesc": str(transaction_desc),
        }

        logging.info(f"Sending STK Push payload: {json.dumps(payload, indent=2)}")

        url = f"{MpesaService._base_url()}/mpesa/stkpush/v1/processrequest"
        resp = requests.post(url, json=payload, headers=headers, timeout=30)
        logging.info(f"M-Pesa response: {resp.text}")

        data = resp.json()

        if resp.status_code >= 400:
            return {"error": "Failed to initiate STK push", "details": data}, 400

        # Save request IDs so callback can match later
        txn = MpesaTransaction.query.filter_by(payment_id=payment.id).first()
        if not txn:
            txn = MpesaTransaction(payment_id=payment.id)

        txn.MerchantRequestID = data.get("MerchantRequestID")
        txn.CheckoutRequestID = data.get("CheckoutRequestID")
        txn.raw_payload = data

        db.session.add(txn)
        db.session.commit()

        return {"message": "STK push initiated", "mpesa": txn.to_dict(), "response": data}, 200

    @staticmethod
    def _extract_callback_metadata(stk_callback: dict):
        """
        Extract Amount, Receipt, TransactionDate, PhoneNumber from CallbackMetadata.
        """
        meta = {}
        cbm = stk_callback.get("CallbackMetadata", {})
        items = cbm.get("Item", []) if cbm else []

        for item in items:
            name = item.get("Name")
            if "Value" in item:
                meta[name] = item["Value"]

        return meta

    @staticmethod
    def handle_stk_callback(payload: dict):
        """
        This should be called by your callback controller.
        It updates MpesaTransaction + Payment + Order and issues tickets on success.
        """
        try:
            stk = payload["Body"]["stkCallback"]
        except Exception:
            return {"error": "Invalid callback payload format", "payload": payload}, 400

        checkout_id = stk.get("CheckoutRequestID")
        result_code = stk.get("ResultCode")
        result_desc = stk.get("ResultDesc")

        txn = MpesaTransaction.query.filter_by(CheckoutRequestID=checkout_id).first()
        if not txn:
            return {"error": "CheckoutRequestID not found", "CheckoutRequestID": checkout_id}, 404

        meta = MpesaService._extract_callback_metadata(stk)

        # Update transaction record (idempotent update)
        txn.ResultCode = result_code
        txn.ResultDesc = result_desc
        txn.MpesaReceiptNumber = meta.get("MpesaReceiptNumber")
        txn.TransactionDate = str(meta.get("TransactionDate")) if meta.get("TransactionDate") else None
        txn.raw_payload = payload

        payment = Payment.query.get(txn.payment_id)
        if not payment:
            db.session.commit()
            return {"error": "Payment linked to transaction not found"}, 404

        # SUCCESS
        if int(result_code) == 0:
            from services.ticket import TicketService  # avoid circular imports
            payment.status = "SUCCESS"
            payment.order.status = "PAID"

            db.session.commit()

            # issue tickets
            TicketService.issue_tickets_for_order(payment.order_id)
            return {"message": "Payment success. Tickets issued.", "order_id": payment.order_id}, 200

        # FAILED
        from services.order import OrderService  # avoid circular imports
        payment.status = "FAILED"
        db.session.commit()

        # Release any reserved inventory
        OrderService.release_reservation(payment.order_id, new_status="FAILED")
        return {"message": "Payment failed. Reservation released.", "order_id": payment.order_id}, 200