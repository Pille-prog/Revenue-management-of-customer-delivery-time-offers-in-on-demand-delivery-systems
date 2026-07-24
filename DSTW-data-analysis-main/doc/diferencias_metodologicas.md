# Diferencias metodológicas: paper baseline vs. sistema actual

Comparación entre el paper de referencia (Mendieta & Klapp 2024, *Revenue management for on-demand delivery platforms via customer delivery time window offers*, `doc/baseline paper/mendieta2024revenue.pdf`) y el sistema que generó los resultados actuales (`delivery-service-time-windows-main`, resultados en `resultados_experimentos_paper/excel/`). Cada afirmación sobre el paper tiene su página; cada afirmación sobre el sistema actual, su archivo.

## Resumen ejecutivo

| Dimensión | Paper baseline | Sistema actual |
|---|---|---|
| Ventanas de tiempo | **Blandas**: entregar tarde está permitido y se penaliza con Λ(atraso) (lineal, α=60; cuadrática en experimento adicional) | **Duras**: una inserción que llegue después del fin de la ventana es infactible; no existen atrasos |
| Postponement | Sí: posponer una orden es una acción central de la política | No existe: la orden se inserta en una ruta al aceptarse o no se ofrece ventana |
| Epochs de decisión | Llegada de request **y** conexión de shopper (asignación de pospuestas, Algoritmo 3) | Solo llegada de request (el login de un courier no gatilla decisiones) |
| Función objetivo | Rechazos (χ=100) + penalizaciones por atraso | Solo rechazos (χ=1); CPR ≡ fracción rechazada |
| Preferencias del cliente (β) | Conocidas individualmente por la plataforma (p. 7) | La plataforma solo conoce las **medias poblacionales** (AVG_BETAS); el simulador usa las individuales |
| Hora de salida del courier | **Anunciada al conectarse** (p. 7: "shoppers communicate the amount of hours they will work") | **Privada**: regla de participación (el courier rechaza asignaciones que no alcanza a completar); la VFA no la ve |
| Oferta de DTW | Slot de ancho fijo W=60 min, T=8 opciones espaciadas 30 min | Deadline desde *ahora*: ventanas [t, t+k·30 min] con k=1..(turno máx/0.5); ancho variable |
| Features de la VFA | 20: cutoff, free time de shoppers, 9 clases de urgencia de pospuestas + sus cuadrados (p. 18) | 9 (8+intercepto): cutoff, slack total, ancho total de TWs, clientes/courier, clientes, couriers, slack×login de couriers por desconectarse, travel total (`HardTW.py`) |
| Exploración | ε-greedy tailored: ε₁=0.1, ε₂=0.7 (posponer), ε₃=0.1 (p. 20, 22) | Sin exploración en el pipeline de producción (existe la variante `vfa-with-exploration`, no usada) |
| Entrenamiento | 50.000 episodios; se usa el θ final; λ_RLS=0.999995 | 15.000 episodios; **selección de modelo BestTheta** (validación cada 100 episodios); λ_RLS=0.9999 |
| Diseño experimental | Grilla de 27 instancias (λ×(µ,D)×β₂) con valores puntuales; F=µ·D=2 fijo en granularidad | 11 escenarios *one-at-a-time* × 10 réplicas; tasas muestreadas dentro de rangos por réplica; F **no** se mantiene constante |
| Capacidad Q | Base 3; sensibilidad {1,3,5} | Base 4; sensibilidad {2,4,6} (settings 0/1/2) |
| Benchmark | Myopic (ec. 19, p. 18) | Idéntico en estructura (`semi-myopic` del código), pero con betas promedio |
| Test | 500 realizaciones independientes por instancia (p. 21) | 500 realizaciones (15500–15999) por réplica — igual |

## 1. Formulación del problema

**Ventanas duras.** El paper permite entregas tardías pagando Λ(t−τ) creciente (p. 8, ec. 21: Λ = (100/α)·max{0, t−τ}, α=60 base). En el sistema actual, `_respect_HardTW` (`lib/policies/allocator/base.py:216`) declara infactible toda inserción con llegada posterior al fin de la ventana de cualquier parada, y `_assignment_respects_work_schedule` exige además que la ruta termine antes de las 16 h. Consecuencias estructurales: 0 atrasos, 100% on-time, el trade-off central del paper ("ofrecer rápido sube aceptación pero arriesga atraso") se transforma en "ofrecer corto sube aceptación pero consume factibilidad futura". El parámetro α y el experimento de penalización cuadrática (§6.3.1–6.3.2 del paper) dejan de existir.

**Sin postponement.** En el paper, al aceptarse una orden la plataforma elige entre insertarla o posponerla, y las pospuestas se asignan en las conexiones de shoppers (Algoritmo 3, p. 17) — es el mecanismo que genera consolidación y el 30.95% de postponement de su instancia representativa. En el sistema actual no existe el concepto: si ninguna inserción factible es más barata que rechazar, no se ofrece ventana. El reoptimizador está desactivado (`DoNothingReoptimizer`; las llamadas a `_reoptimize_and_log` en `platform.py` están comentadas) y el login de un courier solo lo agrega al estado.

**Oferta de ventana.** Paper: se ofrece un slot [τ̄−60, τ̄] de ancho fijo 60 min, eligiendo entre 8 deadlines espaciados 30 min (p. 21). Actual: `FixedAmountTimeWindowsGenerator` genera ventanas [t, t+w] con w = 0.5, 1.0, …, hasta el tiempo máximo de conexión del courier (`DRIVER_MAX_CONNECTION_TIME` de la realización) — con D∈[2,4] son también 8 opciones espaciadas 30 min, pero la ventana *empieza ahora* y su ancho es el deadline completo. Nota: el número de opciones cambia con el experimento (4 opciones con D∈[1,2], 12 con D∈[4,6]).

**Horizonte.** Igual cutoff de requests (14 h). Paper: shoppers hasta las 20 h para garantizar entrega de todo (p. 21). Actual: ninguna ruta puede terminar después de las 16 h (restricción dura), y el servicio/generación de ventanas también se trunca en 16 h.

**Área de servicio.** Idéntica en ambos: círculo de radio 5 con 5 tiendas en el círculo interior de radio 2 (paper Fig. 4, p. 21; `parameters/*/*.json`). Tiempo de servicio 5 min en ambos. Velocidad: 25 km/h en el paper vs. 20 unidades/h actual (`EuclideanDistanceTravelTimesCalculator(1/20, 5/60)`).

## 2. Información disponible para la plataforma

**Preferencias del cliente.** El paper asume β(r) individual conocida ("we consider β(r) to be known", p. 7) y las políticas la usan en las ecs. 19–20. En el sistema actual las políticas estiman la probabilidad de aceptación con las **medias poblacionales** β₀̄, β₁̄ leídas de la realización (`estimate_with_mean_betas`, usada en ambos allocators), mientras el simulador decide la aceptación con las betas verdaderas del cliente y su umbral pre-sorteado (`_is_customer_in_agreement_with_time_window`, common random numbers). Es un supuesto informacional más débil que el del paper.

**Desconexión de couriers.** En el paper, cada shopper anuncia cuántas horas trabajará al conectarse: t_out(v) se revela en el login y forma parte del estado (p. 7, p. 9 ec. 1). En el sistema actual la hora de salida es **privada**: se modela que el courier rechaza toda asignación que no pueda completar antes de irse (equivalente operacional del filtro `fin de ruta < logout` del simulador), y la VFA no dispone de t_out como feature — solo del tiempo conectado transcurrido y del largo máximo de turno (ver `CONTEXT.md`, "regla de participación").

## 3. Método de solución

**Lo que se mantiene igual.** La arquitectura de la política es la misma: cheapest insertion sobre el plan de rutas, costo esperado (1−p̂)·(χ+V(s)) + p̂·(costo inmediato+V(s^x)) (ec. 18 del paper ≡ `cheapest_insertion_allocator.py`), VFA lineal V=ξᵀΘ entrenada con Monte Carlo + RLS no estacionario (Algoritmo 4 del paper, p. 19 ≡ `TrainingPlatform.training_pairs` + `RLS.train`), y el benchmark Myopic de la ec. 19 (≡ `semi-myopic`).

**Features.** El paper usa 20 features centradas en el postponement: tiempo hasta cutoff, free time de los shoppers, y conteo (y cuadrado del conteo) de órdenes pospuestas en 9 clases de urgencia (p. 18). Al no existir postponement, el sistema actual usa 8 features + intercepto orientadas a la holgura de las rutas comprometidas: tiempo hasta cutoff, slack total (Σ fin de ventana − llegada planificada), ancho total de ventanas comprometidas, clientes por courier, clientes totales, número de couriers, slack×tiempo conectado de los couriers próximos al turno máximo, y tiempo de viaje total (`lib/policies/state_features_extractor/HardTW.py`).

**Exploración.** El paper implementa un ε-greedy a medida con tres parámetros, forzando especialmente acciones de postponement (p. 20). El pipeline actual entrena `vfa` **sin exploración** (greedy on-policy); las variantes con exploración/experience replay existen en `scripts/policies/` pero no se usan en producción.

**Hiperparámetros y selección de modelo.** Paper: λ_RLS=0.999995, ξ inicial en 0, 50.000 episodios, se reporta el comportamiento del θ a lo largo del entrenamiento (§6.4). Actual: λ_RLS=0.9999, ε_init=10⁻⁶, 15.000 episodios, y una adición metodológica: cada 100 episodios el modelo recién entrenado se evalúa en 101 realizaciones de validación (15200–15300) y se conserva el mejor θ (`BestTheta`, `train.py`); el test usa ese θ. El paper no hace selección por validación. Contrapartida operativa: el pipeline del cluster borra los outputs de entrenamiento, por lo que el análisis tipo §6.4 (evolución del error/costo, intervalos de confianza de coeficientes, ablación de features, MAE/MAPE) no es reproducible con los datos actuales.

## 4. Diseño experimental

| Aspecto | Paper | Actual |
|---|---|---|
| Instancias | Grilla 3×3×3 = 27: λ∈{4,6,8} (C=λ/F∈{2,3,4}), (µ,D)∈{(2,1),(1,2),(0.66,3)} con F=2 fijo, β₂∈{−1.3,−1.5,−1.7} | Baseline + 8 variaciones de a un parámetro + Q∈{2,6}: 11 escenarios × 10 réplicas (`doc/mapeo_experimentos.md`) |
| Valores de parámetros | Puntuales por instancia | Rangos por escenario; cada réplica re-sortea λ y µ dentro del rango (λ∈[12,15], µ∈[1,2], D∈[2,4], β₁=−1.1±0.1 en el baseline) |
| Heterogeneidad de clientes | β₂ homogéneo por instancia | β₁ heterogéneo por cliente (uniforme, ancho 0.2) |
| Workforce en la sensibilidad | Granularidad con F=2 constante | µ y D varían **sin** mantener F: las variaciones de courier cambian también las horas-persona totales |
| Congestión | C = λ/F definida y controlada | No se controla explícitamente; λ y µ se varían por separado |
| Análisis "instancia representativa" | Una instancia (6,1,2,−1.5) para §6.2–6.4 | Promedios sobre las 10 réplicas de cada escenario |
| Entrenamiento/test por unidad | 50.000 / 500 realizaciones por instancia | 15.000 / 500 por réplica (cada réplica entrena su propio θ) |

## 5. Consecuencias para los KPIs y la comparación de resultados

- **KPIs que desaparecen** (triviales bajo TW duras): on-time deliveries (≡100%), delay medio y máximo (≡0), postponements (≡0%), costo por atraso (≡0). El costo de viaje además está excluido del objetivo en el código actual (seteado a 0 en `stats.py` y `allocator/base.py`).
- **KPIs nuevos**: fracción de requests sin oferta de ventana y su descomposición por causa (sin couriers conectados / rechazo más barato según la política / sin inserción factible), y aceptación condicional a oferta. Capturan el nuevo margen de decisión: en TW duras, "no ofrecer" es la forma de rechazo de la plataforma.
- **Los números no son comparables directamente** entre papers: cambia la escala de costos (χ=1 vs 100, sin componente de atraso), la definición de congestión y el diseño de instancias. Las comparaciones válidas son direccionales (signo y forma de las sensibilidades).
- **Direcciones que se conservan**: más capacidad Q → más savings con retornos decrecientes; clientes más sensibles al deadline (|β| mayor) → menos savings.
- **Direcciones que se invierten**: en el paper los savings del VFA caen con la congestión (λ↑ ⇒ 30.4%→6.9%); en el sistema actual **suben** (6.8%→15.9%), porque bajo TW duras la factibilidad —y no el atraso— es el recurso escaso que la función de valor administra. La discusión completa está en `doc/section6/section6.tex` (§6.2).
