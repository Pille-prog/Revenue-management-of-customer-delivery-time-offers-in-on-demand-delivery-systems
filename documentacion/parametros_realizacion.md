# Parámetros de una Realización: Generación y Uso en Simulación

Cada parámetro del JSON de instancia (ej. `parameters/0/0.json`) tiene dos vidas: cómo se obtiene en `DSTW-input-files` y cómo lo consume `delivery-service-time-windows`. Este documento cubre ambas.

---

## Estructura del JSON de instancia

```json
{
    "stores":    { "locations": [...] },
    "homes":     { "radius": float },
    "customers": { "beta": { "0": {...}, "1": {...} } },
    "requests":  { "arrival_rate": float, "cutoff_time": float },
    "drivers":   { "arrival_rate": float, "length_of_stay": {...}, "cutoff_time": float }
}
```

El JSON de instancia se genera a partir de un **archivo de experimento** (`experiments/*.json`) que define los rangos de análisis de sensibilidad. La instancia es un punto concreto dentro de ese espacio.

---

## `stores.locations`

### Cómo se obtiene

En el experimento se define la lista de coordenadas fija:
```json
"store": { "locations": [[0.0,0.0],[2.0,0.0],[0.0,-2.0],[-2.0,0.0],[0.0,2.0]] }
```
El generador copia las coordenadas directamente, sin sorteo. Las tiendas son **deterministas** en todas las instancias del mismo experimento.

### Cómo se usa en la simulación

Al cargar la realización se crean objetos `Store` con esas posiciones. Su rol es triple:

1. **Asignación a requests y drivers**: tanto cada pedido como cada conductor quedan asociados a una tienda mediante el `store_choice_probability` (ver más abajo). El conductor empieza en su tienda asignada (`login_address`).

2. **Punto de pickup**: el conductor debe pasar por la tienda del pedido antes de ir al hogar. La ruta es siempre `tienda → hogar`.

3. **Cálculo de tiempos de viaje**: la distancia entre tiendas y hogares determina el `travel_time` de cada movimiento:
   ```
   travel_time = (1/speed) * √((x₁−x₂)² + (y₁−y₂)²) + service_time
   ```
   speed: es constante (20 unidades de distancia / hora).
   Las posiciones de las tiendas son el ancla del mapa espacial del problema.

> **Nota — `store_choice_probability`**: este valor no está en el JSON de parámetros, sino en el archivo de realización (`.txt`), pre-sorteado como U(0,1). Al cargarse, se mapea a una tienda dividiendo [0,1] en N franjas iguales (una por tienda). Es un sorteo uniforme discreto congelado en la realización.

---

## `homes.radius`

### Cómo se obtiene

El experimento define una lista de radios (`"radiuses": [5.0]`). Para cada radio se genera una instancia. En la generación, la ubicación de cada hogar se sortea uniformemente sobre el **área** del disco:
```
r     = radius · U(0,1)^0.5      ← raíz para uniformidad en área, no en radio
theta = U(0, 2π)
x, y  = r·cos(theta), r·sin(theta)
```
Se genera **un hogar por cada pedido** de la realización.

### Cómo se usa en la simulación

Cada hogar es la **dirección de entrega** del pedido con igual `id`. El conductor debe llegar físicamente a esta ubicación para ejecutar el `DeliveryEvent`. La distancia entre la tienda del pedido y el hogar es el principal componente del `travel_time` de entrega y, por lo tanto, afecta directamente:
- El tiempo de ocupación del conductor.
- La factibilidad de respetar la ventana de tiempo ofrecida.
- El `delay_penalty` si el conductor llega tarde.

Un radio mayor dispersa más los hogares, aumenta los tiempos de viaje y hace más difícil cumplir ventanas estrechas.

---

## `customers.beta`

### Cómo se obtiene

El experimento define combinaciones de medias e intervalos:
```json
"customer": {
    "beta": {
        "means":           [[5, -0.9], [5, -1.1], [5, -1.3]],
        "interval_widths": [[0.0, 0.2]]
    }
}
```
Se itera el producto cartesiano de medias × anchos. Para cada cliente de una realización, los betas se sortean de forma independiente:
```
β_i ~ U(mean_i − interval_width_i/2,  mean_i + interval_width_i/2)
```
Si `interval_width = 0` el beta es constante e igual a `mean`. Se genera **un cliente por pedido**.

### Cómo se usa en la simulación

Los betas son los coeficientes del **modelo logit de aceptación**. Cuando la política ofrece una ventana de tiempo `[tw.beginning, tw.end]`, se evalúa:

```
tw_corr.end = tw.end − state.time        ← horas hasta el fin de la ventana
U = 1 / (1 + exp(−β₀ − β₁ · tw_corr.end))
```

El cliente **acepta** si:
```
U  >  1 − customer.probability_of_acceptance
```

Interpretación de cada beta:

| Beta | Signo típico | Efecto |
|---|---|---|
| β₀ | positivo (ej. 5) | Intercepto: utilidad base de recibir cualquier ventana |
| β₁ | negativo (ej. −1.1) | Penalización por ventanas más lejanas; cuanto más negativo, más exigente es el cliente con la cercanía de la entrega |

**Uso adicional — estimación de aceptación por el allocator**: el allocator no usa los betas individuales del cliente para elegir la ventana a ofrecer, sino los **betas promedio de la realización** (`AVG_BETAS`, guardados en el estado). Con ellos estima la probabilidad de aceptación esperada al evaluar cada par (ventana, inserción):
```
prob_est = 1 / (1 + exp(−β̄₀ − β̄₁ · tw_corr.end))
expected_cost = (1−prob_est)·cost_rechazo + prob_est·cost_aceptación
```
Los betas individuales solo se revelan al momento de decidir si el cliente acepta.

---

## `customers.beta["*"].interval_width` — `probability_of_acceptance`

Este campo no viene del JSON de parámetros: se sortea U(0,1) para cada cliente durante la generación de la realización. Actúa como un **umbral de aceptación idiosincrático**: corrimiento horizontal del logit para ese cliente específico.

- `probability_of_acceptance ≈ 1` → umbral ≈ 0 → el cliente acepta casi cualquier ventana.
- `probability_of_acceptance ≈ 0` → umbral ≈ 1 → el cliente necesita una utilidad logit casi perfecta para aceptar.

Combinado con β₁, permite que el mismo cliente con alta prob_of_acceptance acepte ventanas lejanas mientras que otro con baja prob_of_acceptance rechace ventanas cercanas.

---

## `requests.arrival_rate`

### Cómo se obtiene

En la función `congestion_and_workforce_parameters_iterator` se definen tasas discretas (ej. `[10, 12, 14, 16]` pedidos/hora o rangos continuos si se usa `random_instance_parameters_iterator`). La tasa de la instancia es uno de esos valores. La realización sortea los tiempos entre llegadas como:
```
inter_arrival ~ Exponential(1 / arrival_rate)
```
Los pedidos se acumulan desde t=0 hasta superar `cutoff_time`. El número total de pedidos **N es aleatorio** (Poisson con media = arrival_rate × cutoff_time).

### Cómo se usa en la simulación

Cada pedido genera un `RequestArrivalEvent` en la cola. Este es el único tipo de evento donde la política toma una **decisión activa** (ofrecer o no ofrecer ventana). Una tasa mayor implica:
- Más oportunidades de revenue.
- Mayor presión sobre los conductores disponibles (más rechazos o delays si la flota no alcanza).
- El cociente `arrival_rate / drivers.arrival_rate` es la métrica clave de congestión del sistema.

---

## `requests.cutoff_time`

### Cómo se obtiene

Constante fija en el código de generación: `REQUESTS_CUTOFF_TIME = 14.0` horas. No es configurable desde el experimento.

### Cómo se usa en la simulación

Es el horizonte de llegada de pedidos: no se generan `RequestArrivalEvents` después de t=14. Sin embargo, los pedidos aceptados antes de ese tiempo pueden seguir siendo entregados después. El `FixedAmountTimeWindowsGenerator` además usa `min(..., 16.0)` como techo de las ventanas ofrecidas (constante `request_cutoff_time = 16.0` en el generador).

---

## `drivers.arrival_rate`

### Cómo se obtiene

Se define en `congestion_and_workforce_parameters_iterator` con tasas discretas (ej. `[1, 1.5, 2]` conductores/hora) o como sorteo continuo U(1.0, 2.0). Los tiempos entre conexiones se generan como:
```
inter_arrival ~ Exponential(1 / arrival_rate)
```
Además, siempre se genera **1 conductor pre-conectado** (`login_time = 0.0`).

### Cómo se usa en la simulación

Cada conductor genera un par de eventos `DriverLoginEvent` / `DriverLogoutEvent`. Al login, se añade el conductor al estado con una ruta vacía; al logout, se elimina del estado. La posición inicial del conductor es la tienda que le fue asignada por `store_choice_probability`.

El número de conductores activos en cada instante es la **capacidad de routing** del sistema. El allocator solo puede insertar un pedido en la ruta de un conductor que esté logueado en ese momento. Si no hay conductores disponibles, el pedido se rechaza (penalización constante).

---

## `drivers.length_of_stay.mean` y `interval_width`

### Cómo se obtiene

Fijos en el generador: `mean = 3.0`, `interval_width = 2.0`. Para cada conductor:
```
length_of_stay ~ U(mean − interval_width/2,  mean + interval_width/2)
               = U(2.0, 4.0)
logout_time    = login_time + length_of_stay
```
El tiempo máximo posible de conexión es `mean + interval_width/2` horas, escrito en el archivo como `DRIVER_MAX_CONNECTION_TIME`.

### Cómo se usa en la simulación

`logout_time` tiene dos efectos concretos:

1. **Restricción de routing**: `driver.execute_movement()` lanza excepción si `arrival_time > logout_time`. El allocator debe verificar que la inserción de un pedido sea factible antes del logout del conductor.

2. **Calibración del generador de ventanas de tiempo**: `FixedAmountTimeWindowsGenerator` lee `DRIVER_MAX_CONNECTION_TIME` del estado para calcular los anchos de ventana disponibles:
   ```
   window_widths = [1·offset, 2·offset, ..., floor(max_connection_time/offset)·offset]
   ```
   Esto significa que un `length_of_stay` mayor permite ofrecer ventanas más amplias, lo que a su vez aumenta la probabilidad logit de aceptación (un `tw_corr.end` más pequeño no necesariamente, pero sí permite más opciones).

---

## `drivers.cutoff_time`

### Cómo se obtiene

Constante fija: `DRIVERS_CUTOFF_TIME = 14.0`. No varía entre instancias.

### Cómo se usa en la simulación

Límite del proceso Poisson de logins: ningún conductor se genera con `login_time ≥ 14.0`. Como `length_of_stay` puede ser hasta 4 horas, conductores que se conectan cerca de t=14 pueden tener `logout_time` hasta t=18, entregando pedidos tardíos.

---

## Resumen: cadena completa de cada parámetro

```
Experimento (JSON)
    │
    ▼
Instancia (JSON)   ←── parámetros de generación
    │
    ▼
Realización (.txt) ←── sorteos aleatorios con semilla
    │
    ├─ stores       → posición fija de tiendas, punto de pickup
    ├─ homes        → destino de entrega por request id
    ├─ customers    → betas (logit) + prob_acceptance (umbral)
    ├─ requests     → tiempos de llegada (Poisson), tienda asignada
    ├─ drivers      → login/logout (Poisson + U), tienda inicial
    ├─ AVG_BETAS    → β̄₀, β̄₁ usados por el allocator para estimar prob de aceptación
    └─ DRIVER_MAX_CONNECTION_TIME → calibra anchos de ventanas ofrecidas
```

### Relaciones cruzadas entre parámetros

| Parámetro | Afecta directamente |
|---|---|
| `arrival_rate` requests / `arrival_rate` drivers | Ratio de congestión: más rechazos si requests >> drivers |
| `homes.radius` | Travel times → factibilidad de ventanas estrechas → delay penalties |
| `beta[1]` (más negativo) | Clientes más exigentes → la política debe ofrecer ventanas más cercanas |
| `length_of_stay` | Tiempo disponible del conductor → cuántos pedidos puede completar; anchos de ventanas disponibles |
| `stores.locations` (distancia entre tiendas) | Travel times entre tienda y hogar cuando un conductor maneja múltiples pedidos de distintas tiendas |
