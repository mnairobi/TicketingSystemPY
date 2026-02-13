from flask_restful import Resource
from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity

from services.me import MeService


class MyOrdersResource(Resource):
    @jwt_required()
    def get(self):
        # user_id = get_jwt_identity()
        user_id = int(get_jwt_identity())
        result, status = MeService.list_my_orders(user_id)
        return result, status


class ClaimOrderResource(Resource):
    @jwt_required()
    def post(self):
        # user_id = get_jwt_identity()
        user_id = int(get_jwt_identity())
        data = request.get_json()

        if not data:
            return {"message": "No input data provided"}, 400

        if "order_id" not in data:
            return {"message": "order_id is required"}, 400

        # For security: require receipt number (recommended)
        if "mpesa_receipt_number" not in data:
            return {"message": "mpesa_receipt_number is required to claim an order"}, 400

        result, status = MeService.claim_order(
            user_id=user_id,
            order_id=data["order_id"],
            phone=data.get("phone"),
            email=data.get("email"),
            mpesa_receipt_number=data.get("mpesa_receipt_number"),
        )
        return result, status