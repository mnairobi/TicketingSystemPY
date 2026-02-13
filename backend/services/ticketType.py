from models.ticketType import TicketType
from models.event import Event
from services.extensions import db


class TicketTypeService:

    @staticmethod
    def create_ticket_type(event_id, name, price, capacity):
        event = Event.query.get(event_id)
        if not event:
            return {"error": "Event not found"}, 404

        tt = TicketType(
            event_id=event_id,
            name=name,
            price=price,
            capacity=capacity,
            sold_count=0
        )
        db.session.add(tt)
        db.session.commit()
        return {"message": "Ticket type created", "ticket_type": tt.to_dict()}, 201

    @staticmethod
    def update_ticket_type(ticket_type_id, **kwargs):
        tt = TicketType.query.get(ticket_type_id)
        if not tt:
            return {"error": "Ticket type not found"}, 404

        allowed = {"name", "price", "capacity"}
        for k, v in kwargs.items():
            if k in allowed:
                setattr(tt, k, v)

        db.session.commit()
        return {"message": "Ticket type updated", "ticket_type": tt.to_dict()}, 200

    @staticmethod
    def list_by_event(event_id):
        types_ = TicketType.query.filter_by(event_id=event_id).all()
        return {"ticket_types": [t.to_dict() for t in types_]}, 200

    @staticmethod
    def get_availability(ticket_type_id):
        tt = TicketType.query.get(ticket_type_id)
        if not tt:
            return {"error": "Ticket type not found"}, 404

        available = max(0, tt.capacity - tt.sold_count)
        return {"ticket_type_id": tt.id, "available": available}, 200