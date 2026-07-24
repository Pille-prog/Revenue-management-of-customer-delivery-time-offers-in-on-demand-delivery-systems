import sys
from generate.realizations.utils import generate_realizations


if __name__ == '__main__':
    experiment = sys.argv[1]
    instance = int(sys.argv[2])
    num_seeds = int(sys.argv[3])

    generate_realizations(experiment, instance, num_seeds)
