from models.event import Event
from services.extensions import db


class EventService:

    @staticmethod
    def create_event(title, description, venue, start_at, end_at=None, is_active=True):
        event = Event(
            title=title,
            description=description,
            venue=venue,
            start_at=start_at,
            end_at=end_at,
            is_active=is_active
        )
        db.session.add(event)
        db.session.commit()
        return {"message": "Event created", "event": event.to_dict()}, 201

    @staticmethod
    def update_event(event_id, **kwargs):
        event = Event.query.get(event_id)
        if not event:
            return {"error": "Event not found"}, 404

        allowed = {"title", "description", "venue", "start_at", "end_at", "is_active"}
        for k, v in kwargs.items():
            if k in allowed:
                setattr(event, k, v)

        db.session.commit()
        return {"message": "Event updated", "event": event.to_dict()}, 200

    @staticmethod
    def get_event(event_id):
        event = Event.query.get(event_id)
        if not event:
            return {"error": "Event not found"}, 404
        return {"event": event.to_dict()}, 200

    @staticmethod
    def list_events(active_only=False):
        q = Event.query
        if active_only:
            q = q.filter_by(is_active=True)
        events = q.order_by(Event.start_at.asc()).all()
        return {"events": [e.to_dict() for e in events]}, 200