# Análisis de Sensibilidad

---

## 1. Propósito

El análisis de sensibilidad busca responder: **¿cómo cambia el desempeño de las políticas (VFA y Semi-myopic) cuando se perturba un parámetro del sistema, manteniendo todo lo demás constante?**

Esto permite identificar qué parámetros tienen mayor impacto en la calidad de las decisiones y si la VFA mantiene su ventaja sobre la Semi-myopic en condiciones distintas a las que fue entrenada.

---

## 2. Estructura general del experimento

El análisis se organiza en **11 experimentos** (0 al 10). Cada experimento corresponde a una configuración de parámetros distinta: el experimento 0 es el **baseline** y los experimentos 1 al 10 son perturbaciones donde se mueve exactamente **un parámetro** respecto al baseline.

Dentro de cada experimento hay **10 instancias** (0 al 9), cada una con sus propios valores de `arrival_rate` de pedidos y conductores, sorteados aleatoriamente dentro del rango definido por el experimento. Esto introduce variabilidad controlada dentro de cada configuración.

```
Experimento 0  (Baseline)     → instancias 0..9
Experimento 1  (Perturbación) → instancias 0..9
...
Experimento 10 (Perturbación) → instancias 0..9
```

---

## 3. Generación de instancias: `random_instance_parameters_iterator`

Para cada experimento, los 10 archivos de parámetros (`parameters/<exp>/0.json` … `9.json`) se generan con la función `random_instance_parameters_iterator`. El mecanismo es:

1. Se leen los parámetros de configuración del experimento desde `experiments/<exp>.json`.
2. Se itera 10 veces. En cada iteración:
   - Los parámetros **fijos** (tiendas, radio de hogares, betas) se copian directamente de la configuración.
   - Las tasas de llegada de pedidos y conductores se **sortean aleatoriamente** dentro del rango definido:
     ```
     request_arrival_rate  ~ U(REQUESTS_ARRIVAL_MIN, REQUESTS_ARRIVAL_MAX)
     driver_arrival_rate   ~ U(DRIVERS_ARRIVAL_MIN,  DRIVERS_ARRIVAL_MAX)
     ```
3. El resultado se guarda en `parameters/<exp>/<i>.json`.

Así, dentro de un mismo experimento las 10 instancias comparten la misma configuración de parámetros fijos pero difieren en las tasas de llegada, generando escenarios con distinto nivel de congestión dentro del mismo régimen.

---

## 4. Generación de realizaciones

Para cada instancia (`<exp>/<i>`) se generan **16.000 realizaciones** (semillas 0 a 15.999), todas usando los parámetros del archivo `parameters/<exp>/<i>.json`:

```
python generate_realizations.py  <exp>  <i>  16000
```

Cada realización es un episodio completo e independiente con el mismo régimen de parámetros pero distinta semilla aleatoria. Las realizaciones son **deterministas dada la semilla**: la misma semilla + mismo archivo de parámetros produce siempre el mismo episodio.

---

## 5. Pipeline completo por instancia (`run_all_experiment_pipeline_profe.py`)

Una vez generadas las realizaciones, el pipeline ejecuta los siguientes pasos en orden para cada `(experimento, instancia, setting)`:

| Paso | Qué hace |
|---|---|
| 1 | Generar 16.000 realizaciones |
| 2 | Entrenar la política VFA durante 15.000 episodios (semillas 0–14.999) |
| 3 | Testear la VFA con el mejor θ sobre semillas 15.500–15.999 (500 realizaciones) |
| 4 | Testear la Semi-myopic sobre las mismas 500 realizaciones de test |
| 5 | Generar archivos Excel con métricas de la VFA |
| 6 | Generar archivos Excel con métricas de la Semi-myopic |
| 7 | Generar archivo Excel de resumen comparativo |
| 8 | Comprimir resultados en ZIP y limpiar carpetas temporales |

Las realizaciones de entrenamiento (0–14.999) y test (15.500–15.999) **no se solapan**, garantizando una evaluación out-of-sample. La política se fija en sus parámetros: `policy = "vfa"`, `features_version = "HardTW"`.

---

## 6. Baseline (Experimento 0)

El baseline define los valores de referencia de todos los parámetros. Los parámetros **fijos** son iguales en todos los experimentos; solo los **rangos de sorteo** cambian entre experimentos.

### Parámetros fijos en todos los experimentos

| Parámetro | Valor |
|---|---|
| Tiendas (`stores.locations`) | 5 tiendas en `[0,0]`, `[2,0]`, `[0,−2]`, `[−2,0]`, `[0,2]` |
| Radio de hogares (`homes.radius`) | 5.0 |
| β₀ (`customers.beta[0]`) | mean = 5, interval_width = 0.0 (constante) |

### Rangos de sorteo y parámetros de simulación en el baseline

| Parámetro | Rango baseline | Media esperada |
|---|---|---|
| `requests.arrival_rate` | U(12, 15) | ~13.5 pedidos/hora |
| `drivers.arrival_rate` | U(1.0, 2.0) | ~1.5 conductores/hora |
| `drivers.length_of_stay.mean` | 3.0 (fijo) | — |
| `drivers.length_of_stay.interval_width` | 2.0 (fijo) → U(2, 4) horas de estadía | — |
| β₁ (`customers.beta[1]`) | mean = −1.1, interval_width = 0.2 → U(−1.2, −1.0) | ~−1.1 |
| `driver_capacities` | 4 paquetes por conductor | — |

El cociente medio de congestión del baseline es aproximadamente **13.5 / 1.5 ≈ 9 pedidos por conductor por hora**.

> **Nota sobre `driver_capacities`**: a diferencia del resto de parámetros, la capacidad por conductor **no está en el archivo de instancia** (`parameters/<exp>/<i>.json`). Es un parámetro de simulación definido en `SimulationParameters` (en `scripts/simulation/`). Esto significa que los experimentos de capacidad (9 y 10) usan exactamente los mismos archivos de realizaciones que el baseline (experimento 0): las mismas 10 instancias, las mismas semillas. Solo cambia la configuración con la que se entrena y testea la política.

---

## 7. Perturbaciones (Experimentos 1 al 10)

Cada experimento perturba **un único parámetro**. Los demás rangos se mantienen idénticos al baseline.

### Experimento 1 — Menos pedidos (baja congestión)
```
REQUESTS_ARRIVAL_MIN = 8,   REQUESTS_ARRIVAL_MAX = 11
```
Rango: U(8, 11) → media ~9.5 pedidos/hora. El sistema está **menos congestionado**: hay más conductores disponibles por pedido, lo que facilita asignar pedidos y ofrecer ventanas cercanas. Permite evaluar si la VFA aprovecha la capacidad ociosa mejor que la Semi-myopic.

### Experimento 2 — Más pedidos (alta congestión)
```
REQUESTS_ARRIVAL_MIN = 16,  REQUESTS_ARRIVAL_MAX = 19
```
Rango: U(16, 19) → media ~17.5 pedidos/hora. El sistema está **muy congestionado**: los conductores se saturan rápidamente y hay más presión para rechazar pedidos o generar delays. Evalúa la robustez de la VFA en condiciones de alta demanda.

### Experimento 3 — Más conductores (mayor oferta)
```
DRIVERS_ARRIVAL_MIN = 2,  DRIVERS_ARRIVAL_MAX = 3
```
Rango: U(2, 3) → media ~2.5 conductores/hora. Mayor capacidad de routing. Los conductores se conectan con más frecuencia, reduciendo la probabilidad de que no haya nadie disponible cuando llega un pedido.

### Experimento 4 — Menos conductores (menor oferta)
```
DRIVERS_ARRIVAL_MIN = 0.5,  DRIVERS_ARRIVAL_MAX = 1.0
```
Rango: U(0.5, 1.0) → media ~0.75 conductores/hora. El recurso más escaso. Evalúa cómo se comportan las políticas cuando la capacidad de entrega es el principal cuello de botella.

### Experimento 5 — Estadías más cortas
```
length_of_stay_mean = 1.5,  length_of_stay_width = 1.0
```
Estadía ~ U(1.0, 2.0) horas. Los conductores se desconectan más rápido. Esto reduce el tiempo disponible para completar entregas y **achica el rango de ventanas de tiempo ofrecibles** (porque `DRIVER_MAX_CONNECTION_TIME = 1.5 + 0.5 = 2.0` horas).

### Experimento 6 — Estadías más largas
```
length_of_stay_mean = 5.0,  length_of_stay_width = 2.0
```
Estadía ~ U(4.0, 6.0) horas. Los conductores permanecen mucho más tiempo conectados. Amplía el rango de ventanas ofrecibles (`DRIVER_MAX_CONNECTION_TIME = 5.0 + 1.0 = 6.0` horas) y reduce la presión de tiempo por entrega.

### Experimento 7 — Clientes más tolerantes (β₁ menos negativo)
```
beta1_mean = −0.9,  beta1_width = 0.2  →  β₁ ~ U(−1.0, −0.8)
```
Un β₁ menos negativo significa que la utilidad logit cae más lentamente cuando la ventana se aleja. Los clientes **aceptan más fácilmente ventanas lejanas**, lo que da más libertad a la política para asignar pedidos a rutas convenientes.

### Experimento 8 — Clientes más exigentes (β₁ más negativo)
```
beta1_mean = −1.3,  beta1_width = 0.2  →  β₁ ~ U(−1.4, −1.2)
```
Un β₁ más negativo penaliza más las ventanas lejanas. Los clientes **solo aceptan ventanas cercanas**, lo que fuerza a la política a ofrecer ventanas muy próximas en el tiempo o arriesgarse a un rechazo.

### Experimento 9 — Baja capacidad por conductor
```
driver_capacities = 2  paquetes por conductor
```
Cada conductor puede transportar como máximo 2 pedidos simultáneamente (frente a 4 del baseline). Esto restringe cuántos pedidos puede tener en ruta al mismo tiempo: si ya lleva 2, no puede aceptar otro hasta entregar uno. La política debe ser más selectiva al asignar pedidos y las rutas se vuelven más sensibles al orden de entrega. Evalúa si la VFA aprende a gestionar correctamente el constraint de capacidad.

### Experimento 10 — Alta capacidad por conductor
```
driver_capacities = 6  paquetes por conductor
```
Cada conductor puede transportar hasta 6 pedidos simultáneamente. El constraint de capacidad deja de ser activo en la mayoría de las situaciones, y la principal restricción pasa a ser el tiempo (ventanas y horario de logout). Evalúa si la VFA puede aprovechar la mayor flexibilidad de carga para reducir costos frente a la Semi-myopic.

---

## 8. Tabla resumen de todos los experimentos

| Exp | Parámetro modificado | Rango (baseline) | Rango (perturbado) | Dirección |
|---|---|---|---|---|
| 0 | — Baseline — | — | — | — |
| 1 | `requests.arrival_rate` | U(12, 15) | U(8, 11) | ↓ menos pedidos |
| 2 | `requests.arrival_rate` | U(12, 15) | U(16, 19) | ↑ más pedidos |
| 3 | `drivers.arrival_rate` | U(1.0, 2.0) | U(2.0, 3.0) | ↑ más conductores |
| 4 | `drivers.arrival_rate` | U(1.0, 2.0) | U(0.5, 1.0) | ↓ menos conductores |
| 5 | `length_of_stay` | mean=3.0, width=2.0 | mean=1.5, width=1.0 | ↓ estadías más cortas |
| 6 | `length_of_stay` | mean=3.0, width=2.0 | mean=5.0, width=2.0 | ↑ estadías más largas |
| 7 | `β₁` (sensibilidad TW) | mean=−1.1, width=0.2 | mean=−0.9, width=0.2 | ↑ clientes más tolerantes |
| 8 | `β₁` (sensibilidad TW) | mean=−1.1, width=0.2 | mean=−1.3, width=0.2 | ↓ clientes más exigentes |
| 9 | `driver_capacities` | 4 paquetes | 2 paquetes | ↓ baja capacidad |
| 10 | `driver_capacities` | 4 paquetes | 6 paquetes | ↑ alta capacidad |

---

## 9. Invariantes entre todos los experimentos

Los siguientes elementos son **idénticos en todos los experimentos** para garantizar que las diferencias observadas sean atribuibles solo al parámetro perturbado:

- Mismas 5 tiendas en las mismas posiciones.
- Mismo radio de hogares (5.0).
- Mismo β₀ = 5 (constante, sin variabilidad).
- Mismo horizonte temporal (`cutoff_time = 14.0` horas).
- Misma política evaluada (VFA con features HardTW + Semi-myopic).
- Mismo número de realizaciones de entrenamiento (15.000) y test (500, semillas 15.500–15.999).
- Mismos hiperparámetros del RLS (λ = 0.9999, ε = 1e-6).
- Misma velocidad de los conductores (20 unidades/hora) y service time (5 minutos).
- Misma `driver_capacities = 4` en los experimentos 0–8 (los experimentos 9 y 10 son la excepción explícita a esta invariante).

---

## 10. Escala del experimento

| Concepto | Cantidad |
|---|---|
| Experimentos | 11 (1 baseline + 10 perturbaciones) |
| Instancias por experimento | 10 |
| Realizaciones por instancia | 16.000 |
| Episodios de entrenamiento | 15.000 (semillas 0–14.999) |
| Episodios de test | 500 (semillas 15.500–15.999) |
| **Total de realizaciones generadas** | **9 × 10 × 16.000 = 1.440.000** ¹ |
| Políticas evaluadas por instancia | 2 (VFA y Semi-myopic) |

> ¹ Los experimentos 9 y 10 (capacidad) reutilizan las realizaciones del experimento 0 (baseline), por lo que no generan realizaciones adicionales. El total físico de archivos de realización es 9 experimentos × 10 instancias × 16.000 semillas = 1.440.000.
