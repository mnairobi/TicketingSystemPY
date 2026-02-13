from flask_restful import Resource
from flask import request
from services.ticketType import TicketTypeService


class TicketTypeListByEventResource(Resource):
    def get(self, event_id):
        result, status = TicketTypeService.list_by_event(event_id)
        return result, status

    def post(self, event_id):
        data = request.get_json()
        if not data:
            return {"message": "No input data provided"}, 400

        required = ["name", "price", "capacity"]
        for field in required:
            if field not in data:
                return {"message": f"{field} is required"}, 400

        result, status = TicketTypeService.create_ticket_type(
            event_id=event_id,
            name=data["name"],
            price=data["price"],
            capacity=data["capacity"]
        )
        return result, status


class TicketTypeResource(Resource):
    def put(self, ticket_type_id):
        data = request.get_json()
        if not data:
            return {"message": "No input data provided"}, 400

        result, status = TicketTypeService.update_ticket_type(ticket_type_id, **data)
        return result, status

    def get(self, ticket_type_id):
        # If you don't have a service method, add one.
        # For now we can use availability as "get".
        result, status = TicketTypeService.get_availability(ticket_type_id)
        return result, status