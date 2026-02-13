from flask_restful import Resource
from services.ticket import TicketService
from models.ticket import Ticket  # if you prefer pure-service, add list method to TicketService


class TicketResource(Resource):
    def get(self, ticket_code):
        result, status = TicketService.get_ticket_by_code(ticket_code)
        return result, status


class OrderTicketsResource(Resource):
    def get(self, order_id):
        # If you want strict service-only pattern, add TicketService.list_tickets_for_order(order_id)
        tickets = Ticket.query.filter_by(order_id=order_id).all()
        return {"tickets": [t.to_dict() for t in tickets]}, 200