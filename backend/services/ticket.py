import os
import uuid
import qrcode
from flask import current_app
from models.ticket import Ticket
from models.order import Order
from services.extensions import db


class TicketService:

    @staticmethod
    def _qr_folder():
        # app/static/qrcodes
        return os.path.join(current_app.root_path, "static", "qrcodes")

    @staticmethod
    def _generate_qr_png_bytes(data: str) -> bytes:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")

        # Convert to PNG bytes
        from io import BytesIO
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    @staticmethod
    def _save_qr_png(ticket_code: str, png_bytes: bytes) -> str:
        folder = TicketService._qr_folder()
        os.makedirs(folder, exist_ok=True)

        filename = f"{ticket_code}.png"
        file_path = os.path.join(folder, filename)

        with open(file_path, "wb") as f:
            f.write(png_bytes)

        # This is the URL path Flask serves automatically
        return f"/static/qrcodes/{filename}"

    @staticmethod
    def issue_tickets_for_order(order_id):
        """
        Create 1 Ticket per quantity bought, only if order is PAID.
        Also generate QR PNG for each ticket and store qr_path.
        """
        order = Order.query.get(order_id)
        if not order:
            return {"error": "Order not found"}, 404

        if order.status != "PAID":
            return {"error": f"Order must be PAID to issue tickets. Current: {order.status}"}, 400

        # Prevent double-issuing
        existing = Ticket.query.filter_by(order_id=order_id).first()
        if existing:
            return {"message": "Tickets already issued", "order_id": order_id}, 200

        created = []

        for item in order.items:
            for _ in range(item.quantity):
                code = uuid.uuid4().hex  # unguessable

                # Generate and save QR image (encodes ticket_code)
                png_bytes = TicketService._generate_qr_png_bytes(code)
                qr_path = TicketService._save_qr_png(code, png_bytes)

                ticket = Ticket(
                    order_id=order.id,
                    ticket_type_id=item.ticket_type_id,
                    ticket_code=code,
                    qr_data=code,      # keep qr_data = code (simple)
                    qr_path=qr_path,   # ✅ path to png in /static
                    status="ISSUED"
                )
                db.session.add(ticket)
                created.append(ticket)

        db.session.commit()

        return {
            "message": "Tickets issued",
            "order_id": order_id,
            "tickets": [t.to_dict() for t in created],
        }, 201

    @staticmethod
    def get_ticket_by_code(ticket_code):
        ticket = Ticket.query.filter_by(ticket_code=ticket_code).first()
        if not ticket:
            return {"error": "Ticket not found"}, 404
        return {"ticket": ticket.to_dict()}, 200

    @staticmethod
    def cancel_ticket(ticket_code):
        ticket = Ticket.query.filter_by(ticket_code=ticket_code).first()
        if not ticket:
            return {"error": "Ticket not found"}, 404

        if ticket.status == "USED":
            return {"error": "Cannot cancel a USED ticket"}, 400

        ticket.status = "CANCELLED"
        db.session.commit()
        return {"message": "Ticket cancelled", "ticket": ticket.to_dict()}, 200