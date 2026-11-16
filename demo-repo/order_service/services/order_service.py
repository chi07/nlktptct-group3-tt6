from order_service.domain.order import Order
from order_service.repositories.order_repository import OrderRepository


def create_order(order: Order, repository: OrderRepository) -> Order:
    """Persist an order and return it.

    post: __return__.total > 0
    post: __return__.status == "created"
    """
    if order.total < 0:
        raise ValueError("Order total must be positive")
    return repository.save_order(order)
