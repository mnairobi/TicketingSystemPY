from flask_mail import Message
from services.extensions import mail
from models.order import Order
from models.ticket import Ticket
import os


class EmailService:

    @staticmethod
    def send_tickets_email(order_id):
        order = Order.query.get(order_id)
        if not order:
            return {"error": "Order not found"}, 404

        if not order.customer_email:
            return {"message": "No customer_email provided; skipping email"}, 200

        # Build ticket summary: VIP x2, Regular x1
        summary_lines = []
        for item in order.items:
            tt_name = item.ticket_type.name if item.ticket_type else f"TicketType#{item.ticket_type_id}"
            summary_lines.append(f"- {tt_name} x {item.quantity}")

        # Ticket codes
        tickets = Ticket.query.filter_by(order_id=order_id).all()
        codes = [t.ticket_code for t in tickets]

        frontend_base = os.getenv("FRONTEND_BASE_URL", "http://localhost:5173")
        order_url = f"{frontend_base}/orders/{order.id}"

        subject = f"Your tickets for {order.event.title if order.event else 'your event'}"

        # Plain text body
        body = (
            f"Hello {order.customer_name},\n\n"
            f"Payment confirmed.\n\n"
            f"Tickets purchased:\n"
            + ("\n".join(summary_lines) if summary_lines else "- (no items found)") +
            "\n\nTicket codes:\n"
            + ("\n".join([f"- {c}" for c in codes]) if codes else "- (no ticket codes found)") +
            f"\n\nView your tickets here:\n{order_url}\n"
        )

        # Optional HTML (nice formatting)
        html = f"""
        <h3>Hello {order.customer_name},</h3>
        <p><strong>Payment confirmed.</strong></p>

        <h4>Tickets purchased</h4>
        <ul>
          {''.join([f"<li>{line[2:]}</li>" for line in summary_lines]) if summary_lines else "<li>(no items found)</li>"}
        </ul>

        <h4>Ticket codes</h4>
        <ul>
          {''.join([f"<li><code>{c}</code></li>" for c in codes]) if codes else "<li>(no ticket codes found)</li>"}
        </ul>

        <p>
          View your tickets here:
          <a href="{order_url}">{order_url}</a>
        </p>
        """

        msg = Message(
            subject=subject,
            recipients=[order.customer_email],
            body=body,
            html=html
        )
        mail.send(msg)

        return {"message": "Ticket email sent"}, 200