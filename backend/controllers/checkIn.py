from flask_restful import Resource
from flask import request
from services.checkIn import CheckInService


class CheckInResource(Resource):
    def post(self):
        data = request.get_json()
        if not data:
            return {"message": "No input data provided"}, 400

        if "ticket_code" not in data:
            return {"message": "ticket_code is required"}, 400

        result, status = CheckInService.check_in_ticket(
            ticket_code=data["ticket_code"],
            staff_user_id=data.get("staff_user_id"),  # optional; if using JWT you can derive from identity
            device_info=data.get("device_info")
        )
        return result, status