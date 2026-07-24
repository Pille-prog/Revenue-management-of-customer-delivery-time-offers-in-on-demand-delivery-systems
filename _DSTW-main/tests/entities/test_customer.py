from lib.entities.customer import Customer


class TestCustomer:
    def test_from_string(self):
        string = "CUSTOMER;0;0.00;1.24;0.80"

        customer = Customer.from_string(string)

        assert customer.id == 0
        assert customer.betas[0] == 0.00
        assert customer.betas[1] == 1.24
        assert customer.probability_of_acceptance == 0.80
