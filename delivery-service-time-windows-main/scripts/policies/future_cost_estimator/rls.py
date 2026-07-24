from lib.policies.model.rls import RLS
from .parameters import EPSILON, LAMBDA


def rls(number_of_features: int) -> RLS:
    return RLS(
        number_of_features = number_of_features,
        epsilon = EPSILON,
        _lambda = LAMBDA,
    )
