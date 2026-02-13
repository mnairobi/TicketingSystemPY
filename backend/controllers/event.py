from flask_restful import Resource
from flask import request
from datetime import datetime
from services.event import EventService


def parse_datetime(value, field_name="datetime"):
    try:
        # Expect "YYYY-MM-DDTHH:MM:SS"
        return datetime.fromisoformat(value)
    except Exception:
        raise ValueError(f"Invalid {field_name}. Use ISO format e.g. 2026-02-15T18:00:00")


class EventListResource(Resource):
    def get(self):
        active_only = request.args.get("active_only", "false").lower() == "true"
        result, status = EventService.list_events(active_only=active_only)
        return result, status

    def post(self):
        data = request.get_json()
        if not data:
            return {"message": "No input data provided"}, 400

        required = ["title", "start_at"]
        for field in required:
            if field not in data:
                return {"message": f"{field} is required"}, 400

        try:
            start_at = parse_datetime(data["start_at"], "start_at")
            end_at = parse_datetime(data["end_at"], "end_at") if data.get("end_at") else None
        except ValueError as e:
            return {"message": str(e)}, 400

        result, status = EventService.create_event(
            title=data["title"],
            description=data.get("description"),
            venue=data.get("venue"),
            start_at=start_at,
            end_at=end_at,
            is_active=data.get("is_active", True)
        )
        return result, status


class EventResource(Resource):
    def get(self, event_id):
        result, status = EventService.get_event(event_id)
        return result, status

    def put(self, event_id):
        data = request.get_json()
        if not data:
            return {"message": "No input data provided"}, 400

        if "start_at" in data:
            try:
                data["start_at"] = parse_datetime(data["start_at"], "start_at")
            except ValueError as e:
                return {"message": str(e)}, 400

        if "end_at" in data and data["end_at"]:
            try:
                data["end_at"] = parse_datetime(data["end_at"], "end_at")
            except ValueError as e:
                return {"message": str(e)}, 400

        result, status = EventService.update_event(event_id, **data)
        return result, status