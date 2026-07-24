from lib.entities.customer import Customer
from lib.entities.request import Request
from lib.platform.platform import Platform
from lib.events.event import Event
from lib.events.simulation.delivery_event import DeliveryEvent
from lib.events.decision_epoch.decision_epoch_event import DecisionEpochEvent
from lib.elements.time_window import TimeWindow

class LoggedPlatform(Platform):
    def _handle_event(self, event: Event):
        print(f"[T={self.state.time:.2f}] {event}")

        super()._handle_event(event)

        if isinstance(event, DecisionEpochEvent):
            print(f"\nCost: {self.cost:.2f}")
            print(f"\n{self.state}")
            print("\n------------\n")


    def _offer_time_window(self) -> TimeWindow:
        time_window = super()._offer_time_window()

        print(f"\nTime window offered: {time_window}")

        return time_window


    def _is_customer_in_agreement_with_time_window(
        self,
        customer: Customer,
        time_window: TimeWindow
    ) -> bool:
        customer_agrees = super()._is_customer_in_agreement_with_time_window(
            customer,
            time_window
        )

        if customer_agrees:
            print(f"{customer} agreed")
        else:
            print(f"{customer} did not agree")

        return customer_agrees


    def _calculate_rejection_penalty(self, request: Request) -> float:
        penalty = super()._calculate_rejection_penalty(request)

        print(f"Penalization cost was {penalty:.2f}")

        return penalty


    def _allocate_order(self) -> float:
        action = super()._allocate_order()

        print(f"[T={self.state.time:.2f}] Allocation cost was {action.immediate_cost:.2f}")

        return action


    def _handle_delivery_event(self, event: DeliveryEvent):
        super()._handle_delivery_event(event)

        delay = max(0, round(self.state.time - event.order.time_window.end, 2))
        
        if delay:
            print(f"[T={self.state.time:.2f}] Order[{event.order.id}] delivered {delay} hours late")
        else:
            print(f"[T={self.state.time:.2f}] Order[{event.order.id}] delivered on time")


    def _reoptimize(self):
        cost = super()._reoptimize()

        print(f"Reoptimization cost was {cost:.2f}")

        return cost
