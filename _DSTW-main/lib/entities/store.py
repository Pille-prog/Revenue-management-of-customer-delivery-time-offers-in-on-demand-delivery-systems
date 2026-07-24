from lib.elements.location import Location
from lib.entities.address import Address


class Store(Address):
    """Hereda de Address. Me parece raro que no use el super
    Cada tienda tiene asociada un id unico (me imagino) y un Location
    """

    def __init__(self, id: int, location: Location):
        self.id = id
        self._location = location
