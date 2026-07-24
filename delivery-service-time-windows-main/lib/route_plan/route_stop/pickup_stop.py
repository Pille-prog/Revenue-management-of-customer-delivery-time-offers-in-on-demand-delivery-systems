from lib.route_plan.route_stop.base import RouteStop
from lib.entities.store import Store


class PickupStop(RouteStop):
    @property
    def address(self) -> Store:
        return self.order.store


    @property
    def type(self):
        return "Pickup"
