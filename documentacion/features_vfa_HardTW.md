# Features del VFA — Extractor HardTW

Archivo: `lib/policies/state_features_extractor/HardTW.py`

El extractor convierte el estado del sistema en un vector numérico φ(s) que el modelo RLS usa para predecir el costo futuro: `V̂(s) = θᵀ · φ(s)`. Se invoca **dos veces por inserción evaluada**: antes (pre-decisión) y después (post-decisión) de aplicar cada inserción de prueba.

---

## Los 8 features

### 1. `time_until_cutoff`
```
max(0,  16.0 − state.time)
```
Tiempo restante (en horas) hasta que dejen de llegar pedidos. Captura la **urgencia global** del episodio: un valor alto significa que aún pueden llegar muchos pedidos; en cero, solo quedan entregas pendientes.

---

### 2. `total_slack`
```
Σ  max(0,  tw.end − arrival_time)    ∀ parada de tipo Delivery en todas las rutas
```
Suma de la holgura de cada entrega respecto a su ventana de tiempo: cuánto tiempo le sobra al conductor para llegar antes de que venza la TW. Un valor alto indica rutas holgadas; bajo, rutas ajustadas con riesgo de delay.

---

### 3. `total_TW_width`
```
Σ  (tw.end − max(tw.beginning, state.time))    ∀ Delivery
```
Ancho total de las ventanas de tiempo activas (recortado al tiempo actual si la ventana ya comenzó). Mide la **flexibilidad agregada** de los pedidos asignados. Ventanas más amplias son más fáciles de respetar.

---

### 4. `total_clients / number_of_drivers`
```
total_clients / number_of_drivers    (0.0 si no hay conductores)
```
Pedidos en ruta por conductor activo. Proxy de la **carga de trabajo promedio** por conductor.

---

### 5. `total_clients`
Número total de paradas de tipo Delivery en todas las rutas activas. Mide el **volumen de trabajo pendiente** sin normalizar.

---

### 6. `number_of_drivers`
Cantidad de conductores logueados en `state.time`. Refleja la **capacidad de routing disponible** en este instante.

---

### 7. `slack_times_login_1 + slack_times_login_2`
```
Para cada conductor i con tiempo_logueado = state.time − driver.login_time:

    si  (max_conn − 2) < tiempo_logueado ≤ (max_conn − 1):
        acumula  slack_ruta_i × tiempo_logueado_i     → slack_times_login_2

    si  tiempo_logueado > (max_conn − 1):
        acumula  slack_ruta_i × tiempo_logueado_i     → slack_times_login_2

Feature = slack_times_login_1 + slack_times_login_2
```
Donde `max_conn = DRIVER_MAX_CONNECTION_TIME` (del estado, = `mean + interval_width/2`).

Este feature intenta capturar la **holgura de rutas que pertenecen a conductores cerca de su desconexión**. Cuanto más tiempo lleva conectado un conductor respecto al máximo posible, más probable es que se desconecte pronto. El producto slack × tiempo_logueado pondera la holgura por esa "antigüedad".

> **Limitación central — La VFA no sabe cuándo se desconectará un conductor.**
>
> En el mundo real, y por diseño del modelo, el tiempo de desconexión (`logout_time`) de cada conductor es **información privada no observable** por la política en el momento de la decisión. Se sortea de U(mean − width/2, mean + width/2) al generar la realización, pero ese valor no se expone como feature.
>
> La política solo sabe **cuánto tiempo lleva conectado** un conductor (`state.time − driver.login_time`), no cuánto tiempo le queda. Usa el máximo teórico de conexión (`max_conn`) como escala de referencia para inferir si un conductor "probablemente" está cerca de desconectarse, pero esto es una **estimación ruidosa**: un conductor con 3 horas logueadas puede desconectarse en 5 minutos o en 1 hora más, y la política no puede distinguir los dos casos.
>
> Esta incertidumbre sobre la disponibilidad futura de los conductores es una fuente estructural de error en la aproximación del costo futuro.

---

### 8. `total_travel_time`
```
Σ  (stop.arrival_time − last_departure_time)    ∀ tramos de todas las rutas
```
Tiempo total de viaje acumulado en todas las rutas activas. Mide el **costo de desplazamiento ya comprometido** en el plan actual. Rutas con mucho travel time dejan menos margen para insertar nuevos pedidos sin generar delays.

---

## Resumen del vector de features

| # | Nombre | Qué captura |
|---|---|---|
| 1 | `time_until_cutoff` | Urgencia temporal global |
| 2 | `total_slack` | Holgura agregada respecto a TW deadlines |
| 3 | `total_TW_width` | Flexibilidad agregada de las ventanas |
| 4 | `clients / drivers` | Carga de trabajo por conductor |
| 5 | `total_clients` | Volumen de trabajo pendiente |
| 6 | `number_of_drivers` | Capacidad de routing disponible |
| 7 | `slack × login (últimas horas)` | Proxy de riesgo de perder conductor con pedidos asignados |
| 8 | `total_travel_time` | Costo de desplazamiento ya comprometido |

El vector tiene **dimensión 8**, por lo que el RLS aprende un vector θ de **9 pesos** (8 features + 1 intercepto añadido automáticamente por el modelo).

---

## Cuándo se extrae el vector

| Momento | Estado que se lee | Uso |
|---|---|---|
| Pre-decisión | Estado actual, sin inserción | `V_pre = θᵀ · φ_pre` → base para calcular el costo de rechazar |
| Post-decisión | Estado con la inserción de prueba aplicada | `V_post = θᵀ · φ_post` → costo futuro si se acepta esta inserción |
| Entrenamiento | Estado guardado durante la simulación | Target = costo real observado desde ese estado hasta fin del episodio |
