from flask_restful import Resource
from services.orderItem import OrderItemService


class OrderItemListResource(Resource):
    def get(self, order_id):
        result, status = OrderItemService.list_for_order(order_id)
        return result, status