# Política Semi-Myopic

Archivo: `scripts/policies/semi_myopic.py`

---

## Componentes

| Componente | Clase | Descripción breve |
|---|---|---|
| Allocator | `NoPostponementCheapestInsertionAllocator` | Elige ventana e inserción en el momento de la llegada |
| Reoptimizer | `DoNothingReoptimizer` | No reoptimiza rutas entre eventos |
| Future Cost Estimator | `MyopicFutureCostEstimator` | Retorna **siempre 0** — ignora costos futuros |
| Visit Times Assigner | `WaitUntilNextTimeWindowVisitTimesAssigner` | El conductor parte lo más tarde posible para llegar justo al inicio de la TW |
| Prob. of Acceptance | `RealProbabilityOfAcceptanceEstimator` | Usa el modelo logit con los **betas promedio** de la realización |

---

## Decisión al llegar un pedido

Cuando ocurre un `REQUEST_ARRIVAL`, el allocator evalúa cada combinación `(ventana de tiempo, posición de inserción en ruta)` y elige la que minimiza el **costo esperado**.

### Paso a paso

**1. Costo de referencia: rechazar**
```
future_cost_pre = MyopicFutureCostEstimator → 0
rejection_cost  = penalty_rechazo + 0  =  c_r
```
El rechazo siempre cuesta la penalización constante `c_r` (no hay costo futuro estimado).

**2. Para cada (ventana TW, inserción factible):**

```
prob_aceptacion = logit(β̄₀, β̄₁, tw_corr.end)    ← betas promedio de la realización

immediate_cost   = Δcosto_ruta_con_inserción        ← delay que añade el nuevo pedido
future_cost_post = 0                                ← myopic: no hay futuro

acceptance_cost  = immediate_cost + 0  =  immediate_cost
```

Solo se considera la inserción si:
```
acceptance_cost < rejection_cost
```
es decir, si el costo inmediato de insertar el pedido es menor que rechazarlo.

**3. Costo esperado de cada acción viable:**
```
expected_cost = (1 − prob) · rejection_cost  +  prob · acceptance_cost
```

**4. Acción elegida:** la de menor `expected_cost`.

---

## Por qué se llama "semi-myopic"

- **Myopic**: el estimador de costo futuro es cero → la política no aprende ni anticipa consecuencias a largo plazo.
- **Semi**: la decisión no es puramente greedy. En lugar de aceptar siempre o rechazar siempre, usa la **probabilidad de aceptación logit** para ponderar los costos y elegir la ventana que maximiza el beneficio esperado.

La política sabe que no todos los clientes aceptarán la ventana ofrecida, por lo que pondera el costo de ese riesgo antes de decidir.

---

## Asignación de tiempos de visita

El `WaitUntilNextTimeWindowVisitTimesAssigner` calcula el departure del conductor como:
```
departure = max(
    max(state.time, driver.readiness_time),        ← conductor libre
    tw.beginning − travel_time                     ← llegar justo al inicio de la TW
)
```
El conductor **espera** si llegar antes no tiene sentido (la TW aún no abre). Esto evita que el conductor llegue antes y tenga que esperar en la puerta del cliente.

---

## Factibilidad de una inserción

Una inserción se acepta solo si cumple las tres restricciones siguientes:

| Restricción | Condición |
|---|---|
| Capacidad del conductor | pedidos cargados simultáneamente ≤ `driver_capacities` |
| Horario del conductor | `route.end_time < driver.logout_time` y `< 16.0` horas |
| Hard Time Windows | `stop.arrival_time ≤ stop.order.tw.end` para todas las paradas |

---

## Resumen del flujo

```
REQUEST_ARRIVAL
    │
    ├─ Generar todas las ventanas de tiempo candidatas (FixedAmountTWGenerator)
    │
    ├─ Para cada TW:
    │       ├─ Estimar prob_aceptacion con logit(β̄₀, β̄₁)
    │       └─ Para cada inserción factible:
    │               ├─ immediate_cost = Δdelay en la ruta
    │               ├─ future_cost = 0  (myopic)
    │               ├─ si immediate_cost < c_r:
    │               │       expected_cost = (1−p)·c_r + p·immediate_cost
    │               │       → guardar como acción candidata
    │               └─ deshacer inserción (exploración no destructiva)
    │
    ├─ Si hay candidatos → ofrecer TW de la acción con menor expected_cost
    └─ Si no hay candidatos → no ofrecer TW → cobrar c_r
```
