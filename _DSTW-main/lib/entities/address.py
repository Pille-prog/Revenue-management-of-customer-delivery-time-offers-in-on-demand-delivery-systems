from lib.elements.location import Location
from lib.entities.locatable import Locatable


class Address(Locatable):
    """
    Hereda de Locatable. Me parece raro ya que en ningun momento se usa el super
    - Tiene un id
    - Guarda un Location como atributo
    """

    def __init__(self, id: int, location: Location):
        self.id = id
        self._location = location

    @classmethod
    def from_string(cls, string: str):
        _, id, x, y = string.strip().split(";")
        location = Location(float(x), float(y))

        return cls(int(id), location)

    def __repr__(self):
        return f"{self.__class__.__name__}[{self.id}][{self.location}]"
