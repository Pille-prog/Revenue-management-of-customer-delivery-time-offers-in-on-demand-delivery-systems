from lib.elements.location import Location


class Locatable:
    """
    Clase que simplemente guarda en un atributo un Location
    """

    def __init__(self, _location: Location):
        self._location = _location

    @property
    def location(self) -> Location:
        return self._location
