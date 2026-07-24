from lib.policies.time_windows_generator.fixed_amount.fixed_amount import (
    FixedAmountTimeWindowsGenerator)
from lib.state.state import State


class TestFixedAmountTimeWindowsGenerator:
    @property
    def described_object(self) -> FixedAmountTimeWindowsGenerator:
        try:
            return self._described_object
        except AttributeError:        
            number_of_windows = 3
            window_width = 1.0
            window_offset = 1.0
            end_of_service_time = 8.0

            self._described_object = FixedAmountTimeWindowsGenerator(
                number_of_windows,
                window_width,
                window_offset,
                end_of_service_time
            )

            return self._described_object

    def test_generate_bumping_into_end_of_service_time(self):
        state = State.initial()
        state.time = 6.5

        assert self.described_object.generate(state) == [[6.5, 7.5], [7.5, 8.5]]


    def test_generate_happy_path(self):
        state = State.initial()

        assert self.described_object.generate(state) == [
            [0.0, 1.0],
            [1.0, 2.0],
            [2.0, 3.0]
        ]
