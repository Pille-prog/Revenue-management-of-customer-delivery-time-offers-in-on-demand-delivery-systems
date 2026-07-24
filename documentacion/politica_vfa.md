# Política VFA (Value Function Approximation)

Archivo: `scripts/policies/vfa.py`

---

## Componentes

| Componente | Clase | Descripción breve |
|---|---|---|
| Allocator | `CheapestInsertionAllocator` | Elige ventana e inserción usando costo futuro aprendido |
| Reoptimizer | `DoNothingReoptimizer` | No reoptimiza rutas entre eventos |
| Future Cost Estimator | `ModelBasedVFAFutureCostEstimator` | Predice costo futuro con un modelo RLS entrenado |
| Modelo | `RLS` | Regresión de Mínimos Cuadrados Recursiva (online) |
| State Features Extractor | versión parametrizable | Extrae el vector de features φ(estado) |
| Visit Times Assigner | `WaitUntilNextTimeWindowVisitTimesAssigner` | Igual que semi-myopic |
| Prob. of Acceptance | `RealProbabilityOfAcceptanceEstimator` | Logit con betas promedio de la realización |

---

## Decisión al llegar un pedido

### Paso a paso

**1. Costo futuro pre-decisión**
```
φ_pre  = state_features_extractor.extract(estado_actual)
V_pre  = θᵀ · φ_pre          ← predicción RLS del costo futuro desde el estado actual
```

**2. Costo de referencia: rechazar**
```
rejection_cost = c_r + V_pre
```
Rechazar cuesta la penalización constante **más** el costo futuro que el modelo predice desde ese estado.

**3. Para cada (ventana TW, inserción factible):**
```
prob_aceptacion = logit(β̄₀, β̄₁, tw_corr.end)   ← betas promedio

immediate_cost    = Δdelay en la ruta con la inserción
φ_post            = state_features_extractor.extract(estado_con_inserción)
V_post            = θᵀ · φ_post                  ← costo futuro post-decisión

acceptance_cost   = immediate_cost + V_post
```

Solo se considera la inserción si:
```
acceptance_cost < rejection_cost
```

**4. Costo marginal esperado:**
```
expected_cost          = (1 − prob) · rejection_cost  +  prob · acceptance_cost
expected_marginal_cost = expected_cost − V_pre
```
Se resta `V_pre` para obtener el **costo incremental** de la acción respecto a no hacer nada. Esto hace la comparación independiente del nivel absoluto de `V_pre`.

**5. Acción elegida:** la de menor `expected_marginal_cost`.

---

## Diferencia clave con semi-myopic

| | Semi-myopic | VFA |
|---|---|---|
| Costo futuro | siempre 0 | `θᵀ · φ(estado)` aprendido |
| Métrica de decisión | `expected_cost` | `expected_marginal_cost = expected_cost − V_pre` |
| Aprende entre episodios | No | Sí (RLS actualiza θ online) |
| Anticipa consecuencias | No | Sí (a través de V_post) |

---

## Modelo RLS (Recursive Least Squares)

El RLS aprende un vector de pesos `θ` que aproxima el costo futuro esperado como función lineal de las features del estado:
```
V̂(estado) = θ₀ + θ₁·φ₁ + θ₂·φ₂ + ... + θₙ·φₙ
           = θᵀ · [1, φ₁, ..., φₙ]    ← incluye intercepto automáticamente
```

### Parámetros del RLS en `vfa.py`

| Parámetro | Valor | Significado |
|---|---|---|
| `epsilon` | 1e-6 | Inicialización de la matriz de covarianza B (pequeña → alta incertidumbre inicial) |
| `_lambda` | 0.9999 | Factor de olvido: 1.0 = sin olvido (datos estacionarios). 0.9999 ≈ estacionario |

### Actualización online (por cada punto de entrenamiento)

```
φ   = [1, φ₁, ..., φₙ]                  ← vector de features (con intercepto)
ŷ   = θᵀ · φ                             ← predicción actual
e   = ŷ − y                              ← error (predicción − target real)
γ   = λ + φ · B · φᵀ
H   = (1/γ) · B
θ   ← θ − H · φᵀ · e                    ← actualización del vector de pesos
B   ← (1/λ) · (B − (1/γ) · B · φᵀ · φ · B)   ← actualización de la covarianza
```

El target `y` durante entrenamiento es el **costo real futuro observado** en el episodio (costo acumulado desde ese estado hasta el final del episodio).

---

## Ciclo de entrenamiento (TrainablePolicy)

La política VFA es una `TrainablePolicy`, lo que le añade el método `train(X, y)`:

```
Episodio k:
    1. simulate() → la política toma decisiones con el θ actual
    2. Recolectar pares (φ(estado_t), costo_futuro_real_t) para cada decisión
    3. policy.train(X, y) → RLS actualiza θ con todos los pares del episodio
    4. Evaluar cada 100 episodios; guardar el θ con menor costo promedio
```

El RLS procesa los datos **punto a punto** dentro del episodio (no en batch), actualizando `θ` y `B` con cada observación.

---

## Asignación de tiempos de visita

Idéntica a semi-myopic (`WaitUntilNextTimeWindowVisitTimesAssigner`):
```
departure = max(
    max(state.time, driver.readiness_time),
    tw.beginning − travel_time
)
```

---

## Factibilidad de una inserción

Mismas tres restricciones que semi-myopic:

| Restricción | Condición |
|---|---|
| Capacidad del conductor | pedidos cargados ≤ `driver_capacities` |
| Horario del conductor | `route.end_time < driver.logout_time` y `< 16.0` |
| Hard Time Windows | `arrival_time ≤ tw.end` para todas las paradas |

---

## Resumen del flujo

```
REQUEST_ARRIVAL
    │
    ├─ V_pre = θᵀ · φ(estado_actual)
    ├─ rejection_cost = c_r + V_pre
    │
    ├─ Para cada TW:
    │       ├─ prob = logit(β̄₀, β̄₁)
    │       └─ Para cada inserción factible:
    │               ├─ immediate_cost = Δdelay
    │               ├─ V_post = θᵀ · φ(estado_con_inserción)
    │               ├─ acceptance_cost = immediate_cost + V_post
    │               ├─ si acceptance_cost < rejection_cost:
    │               │       marginal = (1−p)·rejection + p·acceptance − V_pre
    │               │       → guardar como candidata
    │               └─ deshacer inserción
    │
    ├─ Ofrecer TW con menor expected_marginal_cost
    └─ Si no hay candidatas → no ofrecer → cobrar c_r

Fin del episodio:
    └─ policy.train(X, y) → RLS actualiza θ con pares (features, costo_real_futuro)
```
