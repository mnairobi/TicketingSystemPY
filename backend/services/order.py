from datetime import datetime, timedelta

from models.order import Order
from models.orderItem import OrderItem
from models.ticketType import TicketType
from models.event import Event
from services.extensions import db


class OrderService:
    """
    MVP reservation approach:
    - When order is created, increment TicketType.sold_count (acts as reserved).
    - If payment fails/expired/cancelled, call release_reservation(order_id).
    - If payment succeeds, tickets are issued and reservation becomes "sold".
    """

    @staticmethod
    def create_order(event_id, customer_name, customer_phone, customer_email=None, items=None, user_id=None, hold_minutes=10):
        """
        items format:
        [
          {"ticket_type_id": 1, "quantity": 2},
          {"ticket_type_id": 2, "quantity": 1}
        ]
        """
        items = items or []

        event = Event.query.get(event_id)
        if not event:
            return {"error": "Event not found"}, 404
        if not event.is_active:
            return {"error": "Event is not active"}, 400
        if not items:
            return {"error": "No items provided"}, 400

        # Validate availability + compute totals
        total_amount = 0
        computed_items = []

        for it in items:
            tt = TicketType.query.get(it["ticket_type_id"])
            if not tt or tt.event_id != event_id:
                return {"error": f"Invalid ticket_type_id: {it.get('ticket_type_id')}"}, 400

            qty = int(it.get("quantity", 0))
            if qty <= 0:
                return {"error": "Quantity must be > 0"}, 400

            available = tt.capacity - tt.sold_count
            if qty > available:
                return {"error": f"Not enough tickets for {tt.name}. Available: {available}"}, 400

            unit_price = float(tt.price)
            line_total = qty * unit_price
            total_amount += line_total

            computed_items.append((tt, qty, unit_price, line_total))

        # Create order + reserve counts (single transaction)
        order = Order(
            event_id=event_id,
            user_id=user_id,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email,
            status="PENDING_PAYMENT",
            total_amount=total_amount,
            expires_at=datetime.utcnow() + timedelta(minutes=hold_minutes)
        )

        db.session.add(order)
        db.session.flush()  # so order.id exists before creating items

        for (tt, qty, unit_price, line_total) in computed_items:
            # Reserve
            tt.sold_count += qty

            oi = OrderItem(
                order_id=order.id,
                ticket_type_id=tt.id,
                quantity=qty,
                unit_price=unit_price,
                line_total=line_total
            )
            db.session.add(oi)

        db.session.commit()

        return {
            "message": "Order created. Complete payment to receive tickets.",
            "order": order.to_dict()
        }, 201

    @staticmethod
    def get_order(order_id):
        order = Order.query.get(order_id)
        if not order:
            return {"error": "Order not found"}, 404
        return {"order": order.to_dict()}, 200

    @staticmethod
    def mark_order_paid(order_id):
        order = Order.query.get(order_id)
        if not order:
            return {"error": "Order not found"}, 404
        order.status = "PAID"
        db.session.commit()
        return {"message": "Order marked as PAID", "order": order.to_dict()}, 200

    @staticmethod
    def release_reservation(order_id, new_status="FAILED"):
        """
        Decrement reserved counts for each ticket type in this order.
        Call this when payment fails/expired/cancelled.
        """
        order = Order.query.get(order_id)
        if not order:
            return {"error": "Order not found"}, 404

        if order.status in ("PAID",):
            return {"error": "Cannot release a PAID order reservation"}, 400

        # release holds
        for item in order.items:
            tt = TicketType.query.get(item.ticket_type_id)
            if tt:
                tt.sold_count = max(0, tt.sold_count - item.quantity)

        order.status = new_status
        db.session.commit()

        return {"message": f"Reservation released. Order status = {new_status}", "order": order.to_dict()}, 200

    @staticmethod
    def expire_old_orders():
        """
        Optional: run periodically (cron) to expire orders whose expires_at passed.
        """
        now = datetime.utcnow()
        orders = Order.query.filter(
            Order.status == "PENDING_PAYMENT",
            Order.expires_at.isnot(None),
            Order.expires_at < now
        ).all()

        expired_ids = []
        for o in orders:
            OrderService.release_reservation(o.id, new_status="EXPIRED")
            expired_ids.append(o.id)

        return {"message": "Expired old orders", "expired_order_ids": expired_ids}, 200