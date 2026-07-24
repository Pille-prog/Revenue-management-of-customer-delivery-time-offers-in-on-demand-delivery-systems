from typing import List


class Customer:
    """
    Cada cliente tiene un id unico, un beta (las preferencias personales) y una probabilidad
    de aceptar la ventana de tiempo
    """

    def __init__(self, id: int, betas: List[float], probability_of_acceptance: float):
        self.id = id
        self.betas = betas
        self.probability_of_acceptance = probability_of_acceptance

    @classmethod
    def from_string(cls, string: str):
        _, id, beta0, beta1, prob = string.strip().split(";")
        return cls(int(id), [float(beta0), float(beta1)], float(prob))

    def __repr__(self):
        return (
            f"Customer[{self.id}][[{self.betas[0]:.2f}, {self.betas[1]:.2f}]"
            f", {self.probability_of_acceptance:.2f}]"
        )
