from models.ticket import Ticket
from models.checkIn import CheckIn
from services.extensions import db


class CheckInService:

    @staticmethod
    def check_in_ticket(ticket_code, staff_user_id=None, device_info=None):
        ticket = Ticket.query.filter_by(ticket_code=ticket_code).first()
        if not ticket:
            return {"error": "Invalid ticket"}, 404

        if ticket.status == "CANCELLED":
            return {"error": "Ticket is cancelled"}, 400

        if ticket.status == "USED":
            return {"error": "Ticket already used"}, 400

        # If a CheckIn row exists, block (extra safety)
        if ticket.check_in:
            return {"error": "Ticket already checked in"}, 400

        checkin = CheckIn(
            ticket_id=ticket.id,
            checked_in_by=staff_user_id,
            device_info=device_info
        )

        ticket.status = "USED"

        db.session.add(checkin)
        db.session.commit()

        return {
            "message": "Check-in successful",
            "ticket": ticket.to_dict(),
            "checkin": checkin.to_dict()
        }, 200