from flask_restful import Resource
from flask import request
from services.mpesaTransaction import MpesaTransactionService


class MpesaCallbackResource(Resource):
    def post(self):
        payload = request.get_json(force=True)
        result, status = MpesaTransactionService.handle_callback_payload(payload)
        return result, status