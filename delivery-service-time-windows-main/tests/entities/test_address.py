from lib.entities.address import Address


class TestCustomer:
    def test_from_string(self):
        string = "STORE;0;-0.51;-2.29"

        address = Address.from_string(string)

        assert address.id == 0
        assert address.location.x == -0.51
        assert address.location.y == -2.29
