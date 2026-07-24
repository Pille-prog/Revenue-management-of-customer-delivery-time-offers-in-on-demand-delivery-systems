from lib.elements.action import Action
from lib.state.state import State
from lib.policies.parameters import PolicyParameters
from lib.policies.allocator.parameters import AllocatorParameters
from lib.policies.reoptimizer.parameters import ReoptimizerParameters
from lib.elements.time_window import TimeWindow


class Policy:
    def __init__(self, params: PolicyParameters):
        self.allocator = params.allocator
        self.reoptimizer = params.reoptimizer

        allocator_params = AllocatorParameters.from_policy_parameters(params)
        reoptimizer_params = ReoptimizerParameters.from_policy_parameters(params)

        self.allocator.configurate(allocator_params)
        self.reoptimizer.configurate(reoptimizer_params)


    def offer_time_window(self, state: State) -> TimeWindow:
        #Llama a get_action en allocator y eso lo hace el script de CheapestInsertion
        action, no_vehicle, cost_higher, other_reason = self.allocator.get_action(state)

        if action is None:
            return (None, no_vehicle, cost_higher, other_reason)
        #Guarda la acción en self.cached_action para usarla después.
        self._cache_action(action)

        return action.time_window, no_vehicle, cost_higher, other_reason


    def allocate_order(self, state: State) -> float:
        self._execute_cached_action_on_state(state)

        return self.cached_action


    def reoptimize(self, state: State) -> float:
        self.reoptimizer.reoptimize(state)

        return self.reoptimizer.return_and_reset_cached_cost()


    def _cache_action(self, action: Action):
        self.cached_action = action


    def _execute_cached_action_on_state(self, state: State):
        self._execute_action_on_state(self.cached_action, state)


    def _execute_action_on_state(self, action: Action, state: State):
        self.allocator.execute_action_on_state(action, state)
