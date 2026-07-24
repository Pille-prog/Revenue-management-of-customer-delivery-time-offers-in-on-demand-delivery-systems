# DSTW-data-analysis-main

Solo contiene un jupyter notebook que hace un analisis de datos una vez ya se corrieron los experimentos.
Me da la impresion que se deberia de correr de ultimo

# DSTW-input-files-main
Tiene codigo para generar todas las instancias necesarias


# _DSTW-main

## lib

### elements

 - insertion.py: Esta la clase Insertion que en el init recibe una ruta (Route), orden (Order), pickup_position y delivery_position
 - location.py: Esta la clase Location, en el init recibe las coordenadas (x,y). Tiene diversos
   metodos, como igualdad, obtener una cierta coordenada, resta y entregar representacion en str.
 - movement.py: Esta la clase Movement, en el init recibe un origin (Address), un destino (Address), un departure time y arrival time 
 - time_window.py: Esta la clase TimeWindow, que en el init recibe un inicio y fin. 


### entities

 - address.py: Tiene la clase Address que hereda de Locatable. En el init recibe un id y un location.
 - customer.py: Tiene la clase Customer, que en el init recibe un id, los betas y la probabilidad de aceptacion.
 - driver.py: Tiene la clase Driver que hereda de Locatable. En el init recibe un id unico, un address, tiempo de login y tiempo de logout.
 - home.py: Tiene la clase Home que hereda de Address, en el init recibe un id y un location.
 - locatable.py: Tiene la clase Locatable, que en el init recibe un Location.
 - order.py: Tiene la clase Order, en el init recibe un id, tienda, home, una ventana de tiempo y un atributo de ruta asignado que se inicializa en None
 - request.py: Tiene la clase Request, que en el init recibe un id, un store, un home y customer.
 - store.py: Tiene la clase Store que hereda de Address. Tiene un id unico y un location.

### events

 - decision_epoch/
 - simulation/delivery_event.py: Tiene la clase DeliveryEvent que hereda de SimulationEvent. En el init recibe un time, driver y order.
 - simulation/driver_arrival_event.py: Tiene la clase DriverArrivalEvent que hereda de SimulationEvent. En el init recibe un time, driver, address y order. 
 - simulation/driver_departure_event.py: Tiene la clase DriverDepartureEvent que hereda de SimulationEvent. En el init recibe un time, driver y un address.
 - simulation/driver_logout_event.py: Tiene la clase DriverLogoutEvent que herede de SimulationEvent, en el init recibe un time y un driver. 
 - simulation/pickup_event.py: Tiene la clase PickupEvent que hereda de SimulationEvent, en el init rec
 - simulation/simulation_event.py: Tiene la clase DeliveryEvent que hereda de SimulationEvent. En el init recibe un tiempo, un driver y una orden

 - event.py: Tiene la clase Event, que en el init recibe un tiempo asociado.
 - parameters.py: Parametros del problema nomas




### route_plan

 - route_stop/base.py: Tiene la clase RouteStop, que en el init recibe una orden.  
 - route_stop/delivery_stop.py: Tiene la clase DeliveryStop que hereda de RouteStop.
 - route_stop/pickup_stop.py: Tiene la clase PickupStop que hereda de RouteStop.
 - route.py: Tiene la clase Route, que recibe en el init un id, las paradas y se setea el departure time inicial 
 - route_plan.py: Tiene la clase RoutePlan, que recibe en el init un diccionario con todas las rutas. 
 - route_schedule.py: Tiene la clase RouteSchedule, que en el init recibe el departure time, stop arrival time y los stop departure times. 

### simulation

### state

 - state.py: Tiene la clase State que en el init recibe el costo acumulado, el tiempo, las ordenes, los conductores,
  la ruta asignada y la request.





# delivery-service-time-windows-main


