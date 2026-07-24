from lib.elements.time_window import TimeWindow
from lib.entities.home import Home
from lib.entities.request import Request
from lib.entities.store import Store


class Order:
    """
    Cada orden tiene un id unico, una tienda, un home y una ventana de tiempo para cumplir
    """

    def __init__(self, id: int, store: Store, home: Home, time_window: TimeWindow):
        self.id = id
        self.store = store
        self.home = home
        self.time_window = time_window
        self.assigned_route = None

    @classmethod
    def from_request_and_time_window(cls, request: Request, time_window: TimeWindow):
        return cls(request.id, request.store, request.home, time_window)

    def assign_to_route(self, route):
        self.assigned_route = route

    def unassign(self):
        self.assigned_route = None

    @property
    def is_assigned(self):
        return self.assigned_route is not None

    def __repr__(self):
        s = f"Order[{self.id}][{self.store}, {self.home}, {self.time_window}]"
        if not self.is_assigned:
            s += " -> UNASSIGNED"

        return s
