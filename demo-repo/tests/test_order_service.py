from order_service.domain.order import Order
from order_service.repositories.order_repository import OrderRepository
from order_service.services.order_service import create_order


def test_create_order_persists_positive_order_and_marks_created() -> None:
    repository = OrderRepository()
    order = Order(total=125)

    result = create_order(order, repository)

    assert result is order
    assert result.status == "created"
    assert repository.saved_orders == [order]


def test_negative_order_is_rejected_before_persisting() -> None:
    repository = OrderRepository()
    order = Order(total=-1)

    try:
        create_order(order, repository)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for a negative total")

    assert repository.saved_orders == []
