from lib.route_plan.route import Route
from lib.entities.order import Order


class Insertion:
    def __init__(
        self,
        route: Route,
        order: Order,
        pickup_position: int,
        delivery_position: int
    ):
        self.route = route
        self.order = order
        self.pickup_position = pickup_position
        self.delivery_position = delivery_position

    def __repr__(self):
        return (f"Insertion[Route[{self.route.id}], Order[{self.order.id}], "
                f"{self.pickup_position}, {self.delivery_position}]")
