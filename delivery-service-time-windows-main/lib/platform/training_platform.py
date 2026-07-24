from lib.events.decision_epoch.request_arrival_event import RequestArrivalEvent
from lib.events.decision_epoch.driver_login_event import DriverLoginEvent
from lib.platform.platform import Platform
from lib.policies.state_features_extractor.base import StateFeaturesExtractor
from typing import List, Tuple


REQUESTS_CUTOFF_TIME = 16.0

#Herdad de la clase platform.
class TrainingPlatform(Platform):
    def __init__(self, state_features_extractor: StateFeaturesExtractor):
        self.state_features_extractor = state_features_extractor


    def simulate(self, *args):
        #Antes de empezar borra la memoria anterior
        self._reset_memory()

        #Extrae los features a partir del estado en que se encuentra
        self._log_state_features()

        #Corre la simulación normal
        super().simulate(*args)


    def _reset_memory(self):
        self.features: List[List[float]] = []
        self.accumulated_costs: List[float] = []

    #Cuando ocurre un evento de pedido.
    def _handle_request_arrival_event(self, event: RequestArrivalEvent):
        #Guarda features del nuevo estado
        #print(f">>> Llegó un request a tiempo {event.time}", flush=True)
        super()._handle_request_arrival_event(event)
        #Guarda costo acumulado hasta ese instante
        self._log_state_features()

    #Cuando se conecta un conductor
    def _handle_driver_login_event(self, event: DriverLoginEvent):
        #Guarda los featues de cuando se conecta un conductor
        super()._handle_driver_login_event(event)
        #print(features := self.state_features_extractor.extract(self.state), "Cost:", self.cost)

        #self._log_state_features()


    def _log_state_features(self):
        if self.state.time > REQUESTS_CUTOFF_TIME:
            return

        features = self.state_features_extractor.extract(self.state)
        #print("Features extracted al entrenar", features)

        self.features.append(features)
        

        self.accumulated_costs.append(self.cost)


    @property
    def training_pairs(self) -> Tuple[List[List[float]], List[float]]:
        future_costs = [self.cost - cost for cost in self.accumulated_costs]

        return self.features, future_costs
