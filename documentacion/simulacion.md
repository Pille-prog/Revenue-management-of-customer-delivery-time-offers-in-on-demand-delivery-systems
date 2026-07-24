# Funcionamiento de la Simulación

Archivo fuente: `lib/platform/platform.py`. La simulación es **orientada a eventos**: mantiene una cola ordenada de eventos y los procesa en orden cronológico hasta vaciarla.

---

## 1. Carga de la realización (`load_realization`)

El archivo `.txt` se lee en orden fijo:

| Bloque | Qué carga |
|---|---|
| Stores | Posiciones fijas de tiendas |
| Homes | Ubicación del hogar de cada cliente (indexado por request id) |
| Customers | β₀, β₁ y `probability_of_acceptance` de cada cliente |
| Requests | `arrival_time` y `store_choice_prob` → genera `RequestArrivalEvent` |
| Drivers | `login_time`, `logout_time` y `store_choice_prob` → genera `DriverLoginEvent` + `DriverLogoutEvent` |
| `AVG_BETAS` | Promedio de betas de la realización, guardado en el estado |
| `DRIVER_MAX_CONNECTION_TIME` | Tiempo máximo de conexión de un conductor, guardado en el estado |

### Asignación de tienda a requests y drivers

Tanto requests como drivers tienen un `store_choice_prob` ∈ [0, 1] sorteado de U(0,1) en la generación. Al cargar, se mapea a una tienda con:

```
limits = [0, 1/N, 2/N, ..., 1]   (N = número de tiendas)
tienda i  si  i/N ≤ prob ≤ (i+1)/N
```

Es equivalente a un sorteo discreto uniforme sobre las tiendas, pero fijo en la realización.

---

## 2. Cola de eventos y prioridades

La cola es una `SortedList` con clave `[-time, priority]`. `pop()` extrae siempre el evento de **menor tiempo**. Cuando dos eventos coinciden en tiempo, se resuelve por prioridad:

| Prioridad | Evento |
|---|---|
| 6 (mayor) | `DRIVER_ARRIVAL` |
| 5 | `DELIVERY` |
| 4 | `PICKUP` |
| 3 | `DRIVER_DEPARTURE` |
| 2 | `DRIVER_LOGOUT` |
| 1 | `REQUEST_ARRIVAL` |
| 0 | `DRIVER_LOGIN` |

---

## 3. Ciclo principal (`simulate`)

```
while eventos no vacíos:
    evento = pop()          # menor tiempo (y mayor prioridad si empate)
    state.time = evento.time
    handle_event(evento)
    actualizar próximo departure
```

Después de cada evento se recalcula cuál ruta tiene el próximo `departure_time` pendiente y se añade su `DriverDepartureEvent` si corresponde.

---

## 4. Manejo de cada tipo de evento

### 4.1 `REQUEST_ARRIVAL`

Flujo completo al llegar un pedido:

```
1. Guardar request en estado
2. policy.offer_time_window(state)
       → allocator.get_action(state)
       → retorna (time_window, flags de rechazo)
3. ¿Cliente acepta la ventana?
   SÍ → accept_request_with_time_window(tw)
        → policy.allocate_order(state)   [inserta en ruta, suma immediate_cost]
   NO → delete_request()
        → sumar rejection_penalty al costo acumulado
```

**Modelo de aceptación (Logit):**

Se corrige la ventana al tiempo actual:
```
tw_corr.beginning = tw.beginning - state.time
tw_corr.end       = tw.end       - state.time   (horas restantes hasta el fin de la ventana)
```

La utilidad del cliente es:
```
U = 1 / (1 + exp(−β₀ − β₁ · tw_corr.end))
```

- β₀ > 0: intercepto (utilidad base de aceptar).
- β₁ < 0: penalización por ventanas más lejanas en el tiempo.

El cliente **acepta** si:
```
U > 1 − customer.probability_of_acceptance
```

- `probability_of_acceptance` ≈ 1 → umbral ≈ 0 → cliente casi siempre acepta.
- `probability_of_acceptance` ≈ 0 → umbral ≈ 1 → cliente casi nunca acepta.

Si no se puede ofrecer ventana (sin conductores disponibles, costo demasiado alto, u otra razón), se registra en stats sin ofrecer y se cobra igual el `rejection_penalty`.

### 4.2 `DRIVER_LOGIN`

El conductor se añade al estado con una ruta vacía asociada a su id.

### 4.3 `DRIVER_LOGOUT`

El conductor se elimina del estado.

### 4.4 `DRIVER_DEPARTURE`

```
1. Calcular travel_time desde posición actual del driver hasta destino
2. Avanzar la ruta del driver (step_route_for_driver) → obtener siguiente stop
3. Actualizar posición del driver (execute_movement)
4. Agregar DriverArrivalEvent al tiempo = state.time + travel_time
```

**Cálculo de tiempo de viaje (Euclidean):**
```
travel_time = √((x₁−x₂)² + (y₁−y₂)²) + 5/60   [horas]
```
El término `5/60` es el **service time** (5 minutos fijos por parada).

### 4.5 `DRIVER_ARRIVAL`

- Si llega a una **tienda** → crea `PickupEvent` en `state.time`.
- Si llega a un **hogar** → crea `DeliveryEvent` en `state.time`.

### 4.6 `PICKUP`

El conductor registra que carga la orden (`driver.execute_pickup(order)`).

### 4.7 `DELIVERY`

```
1. driver.execute_delivery(order)
2. state.remove_order(order)
3. Registrar delay = max(0, state.time − order.time_window.end)
```

---

## 5. Costos acumulados

El estado acumula un único escalar `accumulated_cost`. Se le suman tres tipos de penalización:

| Tipo | Cuándo | Fórmula |
|---|---|---|
| **Rechazo** | Cliente rechaza o no se puede ofrecer TW | constante `c_r` (configurable) |
| **Delay de inserción** | Al aceptar: `action.immediate_cost` | costo de inserción en la ruta |
| **Delay de entrega** | Al entregar fuera de ventana | `c_d × max(0, t_entrega − tw.end)` |

El `immediate_cost` del `action` lo calcula el **allocator** (cheapest insertion) al construir la acción; incluye el costo de insertar el nuevo pedido en la ruta del conductor elegido.

---

## 6. Parámetros de simulación (`SimulationParameters`)

| Parámetro | Qué controla |
|---|---|
| `decision_model` | Modelo logit de aceptación del cliente |
| `penalizer` | Penalizadores de rechazo (constante)|
| `travel_times_calculator` | Distancia euclidiana + service time |
| `driver_capacities` | Capacidad máxima de pedidos por conductor (por defecto ∞) |

Las 6 versiones de parámetros (`v0`–`v5` en `scripts/simulation/`) difieren en los valores numéricos de estas penalizaciones.

---

## 7. Flujo completo resumido

```
load_realization()
    ├── carga stores, homes, customers
    ├── crea RequestArrivalEvents (uno por request del .txt)
    └── crea DriverLoginEvent + DriverLogoutEvent (uno por driver del .txt)

simulate()
    loop:
        REQUEST_ARRIVAL  → ofrecer TW → logit → aceptar/rechazar → insertar en ruta
        DRIVER_LOGIN     → añadir driver al estado
        DRIVER_LOGOUT    → remover driver del estado
        DRIVER_DEPARTURE → calcular viaje → agregar DRIVER_ARRIVAL
        DRIVER_ARRIVAL   → agregar PICKUP o DELIVERY
        PICKUP           → driver carga orden
        DELIVERY         → driver entrega orden, registrar delay
```
