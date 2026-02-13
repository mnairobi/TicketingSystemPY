from models.orderItem import OrderItem
from services.extensions import db


class OrderItemService:

    @staticmethod
    def create_order_item(order_id, ticket_type_id, quantity, unit_price):
        line_total = quantity * float(unit_price)
        item = OrderItem(
            order_id=order_id,
            ticket_type_id=ticket_type_id,
            quantity=quantity,
            unit_price=unit_price,
            line_total=line_total
        )
        db.session.add(item)
        db.session.commit()
        return {"message": "Order item created", "order_item": item.to_dict()}, 201

    @staticmethod
    def list_for_order(order_id):
        items = OrderItem.query.filter_by(order_id=order_id).all()
        return {"items": [i.to_dict() for i in items]}, 200