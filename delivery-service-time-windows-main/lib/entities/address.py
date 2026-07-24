from lib.elements.location import Location
from lib.entities.locatable import Locatable


class Address(Locatable):
    def __init__(self, id: int, location: Location):
        self.id = id
        self._location = location


    @classmethod
    def from_string(cls, string: str):
        #Toma un string ignora la primera notación del string y obtiene id, posición x y posición y
        #El string que recibe es de un archivo de texto. formato: (nombre_store, id, posicion x, posicion y).
        _, id, x, y = string.strip().split(";")

        #Llama a la clase location que necesita como init el x e y.
        location = Location(float(x), float(y))

        #Llama al método clase para guardar el id como int y la location.
        return cls(int(id), location)


    def __repr__(self):
        return f"{self.__class__.__name__}[{self.id}][{self.location}]"
