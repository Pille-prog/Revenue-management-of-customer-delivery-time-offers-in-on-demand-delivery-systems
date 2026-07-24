from lib.entities.customer import Customer
from lib.entities.home import Home
from lib.entities.store import Store


class Request:
    """

    Una request tiene un id unico, tienda asociada, una casa y un cliente
    """

    def __init__(self, id: int, store: Store, home: Home, customer: Customer):
        self.id = id
        self.store = store
        self.home = home
        self.customer = customer

    def __repr__(self):
        return f"Request[{self.id}][{self.store}, {self.home}, {self.customer}]"
