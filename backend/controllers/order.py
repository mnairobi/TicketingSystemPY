from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restful import Resource
from flask import request
from services.order import OrderService


class OrderCreateResource(Resource):

    @jwt_required(optional=True)  # ✅ allow guests + logged-in users
    def post(self):
        data = request.get_json()
        if not data:
            return {"message": "No input data provided"}, 400

        required = ["event_id", "customer_name", "customer_phone", "items"]
        for field in required:
            if field not in data:
                return {"message": f"{field} is required"}, 400

        # If logged in, identity will be available; otherwise None
        user_id = get_jwt_identity()
        if user_id is not None:
            user_id = int(user_id)  # because we store JWT identity as str

        result, status = OrderService.create_order(
            event_id=data["event_id"],
            customer_name=data["customer_name"],
            customer_phone=data["customer_phone"],
            customer_email=data.get("customer_email"),
            items=data["items"],
            user_id=user_id,  # ✅ attach automatically if logged in
        )
        return result, status


class OrderResource(Resource):
    def get(self, order_id):
        result, status = OrderService.get_order(order_id)
        return result, status

    def delete(self, order_id):
        # Cancel/Release reservation manually
        result, status = OrderService.release_reservation(order_id, new_status="CANCELLED")
        return result, status