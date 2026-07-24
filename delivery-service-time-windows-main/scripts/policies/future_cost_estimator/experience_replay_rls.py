from lib.policies.model.experience_replay_rls import ExperienceReplayRLS
from .parameters import EPSILON, LAMBDA


def experience_replay_rls(number_of_features: int) -> ExperienceReplayRLS:
    return ExperienceReplayRLS(
        number_of_features = number_of_features,
        epsilon = EPSILON,
        _lambda = LAMBDA,
        buffer_size = 100_000,
        sample_size = 100
    )
