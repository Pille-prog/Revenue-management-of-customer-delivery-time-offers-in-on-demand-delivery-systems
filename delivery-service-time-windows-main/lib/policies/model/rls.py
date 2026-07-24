from lib.policies.model.base import Model
from typing import List, Dict
import numpy as np
import json
import os 


class RLS(Model):
    def __init__(self, number_of_features: int, epsilon: float, _lambda: float):
        #self.dimension = number_of_features
        self.dimension = number_of_features + 1
        self.epsilon = epsilon  # small constant that multiplies the initial matrix
        self._lambda = _lambda  # forgetting factor in (0, 1]. 1 is for stationary data
        self.episode_errors = []
        self.mean_episode_error = 0.0

        self.theta = np.matrix(np.zeros(self.dimension)).T
    
        self.B = epsilon * np.matrix(np.identity(self.dimension))
        self.learning_rate = 10e-5
        self._episode_counter = 0
        self.episode_error = []
        """
        self.feature_names = [
            "time_until_cutoff",
            "total slack",
            "orders due 30",
            "order due 60",
            "order due 90",
            "order due 120",
            "order due 150",
            "order due 180",
            "order due 210",
            "order due 240",
        ]

        self._episode_counter = 0
        # Listas para almacenar los datos de X e y a lo largo de los episodios.
        self._X_accumulator = []
        self._y_accumulator = []
        # Frecuencia con la que se ejecutará el análisis.
        self.ANALYSIS_FREQUENCY = 100
        """
        

    def predict(self, Xi: List[float]) -> float:
        #return (self.theta.T * np.matrix(Xi).T).item()
        return (self.theta.T * np.matrix([1] + Xi).T).item()


    def save(self, path: str):
        with open(path, "w") as file:
            json.dump(self.parameters, file, indent=2)


    def load(self, path: str):
        with open(path, "r") as file:
            parameters = json.load(file)

        self.set_parameters(parameters)


    def set_parameters(self, parameters: Dict[str, List[float]]):
        if isinstance(parameters, dict):
            self.theta = np.matrix(parameters["theta"]).T
            self.B = np.matrix(parameters["B"])

        elif isinstance(parameters, list):
            self.theta = np.matrix(parameters).T

        return self


    @property
    def parameters(self) -> List[float]:
        theta = self.theta.T.tolist()[0]
        B = self.B.tolist()

        return {
            "theta": theta,
            "B": B
        }


    def train(self, X: List[List[float]], y: List[float]):
        self._episode_counter += 1
        
        for Xi, yi in zip(X, y):
            self._execute_training_step(Xi, yi)
        
        self.mean_episode_error = np.mean(np.abs(self.episode_errors))
        


    def _phi(self, Xi: List[float]) -> np.matrix:
        #return np.matrix(Xi)
        return np.matrix([1] + Xi)


    def _execute_training_step(self, Xi: List[float], yi: float):
        phi = self._phi(Xi)
        prediction = self.predict(Xi)
        error = prediction - yi
        self.episode_errors.append(error)

        self.gamma = (self._lambda + phi * self.B * phi.T).item()
        self.H = (1 / self.gamma) * self.B
        self.theta = self.theta - self.H * phi.T * error


        self.B = (1 / self._lambda) * (self.B - (1 / self.gamma) * self.B * phi.T * phi * self.B)
    
    def _execute_training_step_sgd(self, Xi: List[float], yi: float):
        phi = self._phi(Xi)
        prediction = self.predict(Xi)
        #error = yi - prediction
        #error = np.clip(error, -3, 3)

        self.theta += self.learning_rate * (yi - prediction) * phi.T
    
    def save_episode_errors(self, path: str):
        with open(path, "w") as file:
            json.dump(self.episode_errors, file, indent=2)

