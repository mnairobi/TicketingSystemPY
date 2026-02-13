


# def register_routes(app):
#     from flask_restful import Api
#     CORS(app, resources={r"/*": {"origins": "http://localhost:5173"}}, supports_credentials=True)

#     api = Api(app)


# from flask_restful import Api

from controllers.user import (
    UserRegisterResource, UserLoginResource, UserResource, UserListResource
)
from controllers.event import EventListResource, EventResource
from controllers.ticketType import TicketTypeListByEventResource, TicketTypeResource
from controllers.order import OrderCreateResource, OrderResource
from controllers.orderItem import OrderItemListResource
from controllers.payment import MpesaPaymentInitResource, MpesaStkPushResource
from controllers.mpesa import MpesaCallbackResource
from controllers.ticket import TicketResource, OrderTicketsResource
from controllers.checkIn import CheckInResource
from controllers.me import MyOrdersResource, ClaimOrderResource

from flask_cors import CORS

def register_routes(app):
    from flask_restful import Api
    CORS(app, resources={r"/*": {"origins": "http://localhost:5173"}}, supports_credentials=True)
    api = Api(app)

    # Auth / Users
    api.add_resource(UserRegisterResource, "/api/auth/register")
    api.add_resource(UserLoginResource, "/api/auth/login")
    api.add_resource(UserListResource, "/api/users")
    api.add_resource(UserResource, "/api/users/<int:user_id>")

    # Events
    api.add_resource(EventListResource, "/api/events")
    api.add_resource(EventResource, "/api/events/<int:event_id>")

    # Ticket Types
    api.add_resource(TicketTypeListByEventResource, "/api/events/<int:event_id>/ticket-types")
    api.add_resource(TicketTypeResource, "/api/ticket-types/<int:ticket_type_id>")

    # Orders
    api.add_resource(OrderCreateResource, "/api/orders")
    api.add_resource(OrderResource, "/api/orders/<int:order_id>")
    api.add_resource(OrderItemListResource, "/api/orders/<int:order_id>/items")

    # Payments + M-Pesa
    api.add_resource(MpesaPaymentInitResource, "/api/payments/mpesa")
    api.add_resource(MpesaStkPushResource, "/api/payments/<int:payment_id>/stk")
    api.add_resource(MpesaCallbackResource, "/api/mpesa/callback")

    # Tickets + Check-in
    api.add_resource(TicketResource, "/api/tickets/<string:ticket_code>")
    api.add_resource(OrderTicketsResource, "/api/orders/<int:order_id>/tickets")
    api.add_resource(CheckInResource, "/api/checkins")

    # "Me" endpoints
    api.add_resource(MyOrdersResource, "/api/me/orders")
    api.add_resource(ClaimOrderResource, "/api/me/claim-order")