from lib.elements.location import Location
from lib.entities.address import Address


class Home(Address):
    """
    Cada Home tiene un id unico asociado y un Location
    """

    def __init__(self, id: int, location: Location):
        self.id = id
        self._location = location
