from lib.entities.address import Address
from lib.elements.location import Location


class Store(Address):
    def __init__(self, id: int, location: Location):
        self.id = id
        self._location = location
