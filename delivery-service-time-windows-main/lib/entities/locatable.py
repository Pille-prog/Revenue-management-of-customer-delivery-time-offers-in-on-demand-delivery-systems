from lib.elements.location import Location


class Locatable:
    @property
    def location(self) -> Location:
        return self._location
