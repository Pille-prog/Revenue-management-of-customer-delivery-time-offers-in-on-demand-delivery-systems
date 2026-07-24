from lib.route_plan.route_stop.base import RouteStop
from lib.entities.home import Home


class DeliveryStop(RouteStop):
    @property
    def address(self) -> Home:
        return self.order.home


    @property
    def type(self):
        return "Delivery"
