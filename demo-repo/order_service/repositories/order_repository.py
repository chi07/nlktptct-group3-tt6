from order_service.domain.order import Order


class OrderRepository:
    def __init__(self) -> None:
        self.saved_orders: list[Order] = []

    def save_order(self, order: Order) -> Order:
        order.status = "created"
        self.saved_orders.append(order)
        return order
