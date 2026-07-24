class Location:
    """
    - Clase que contiene la ubicacion como coordenadas (x, y).
    - Tiene para verificar si un lugar es igual a otro.
    - Tiene para retornar alguna de las dos coordenadas
    - Tiene para restar las coordenadas de un lugar en especifico con otro
    """

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y

    def __eq__(self, other):
        return (self[0] == other[0]) and (self[1] == other[1])

    def __getitem__(self, index: int) -> float:
        return [self.x, self.y][index]

    def __sub__(self, other):
        return Location(self.x - other.x, self.y - other.y)

    def __repr__(self):
        return f"({self.x:.2f}, {self.y:.2f})"
