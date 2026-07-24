# Mapeo de experimentos — Análisis de sensibilidad DSTW

Este documento mapea cada carpeta numérica de `resultados_experimentos_paper/excel/` a la variación de parámetros que representa. Los valores fueron verificados directamente contra los archivos de parámetros en `DSTW-input-files-main/parameters/<experimento>/<réplica>.json` y contra los settings de simulación en `delivery-service-time-windows-main/scripts/simulation/v*.py`.

## Estructura de carpetas

```
excel/<experimento>/<réplica>/<setting>/
├── semi-myopic.xlsx     # KPIs por realización de test, política benchmark
├── vfa.HardTW.xlsx      # KPIs por realización de test, política VFA
└── summary.xlsx         # promedio de KPIs de ambas políticas (una columna por política)
```

- **experimento** (0–8): qué parámetro del sistema se varía respecto al baseline.
- **réplica** (0–9): 10 muestras independientes; dentro de cada experimento, las tasas de llegada se sortean de forma aleatoria dentro del rango del experimento (por eso cada réplica tiene tasas levemente distintas).
- **setting** (0–2): capacidad del vehículo (Q = 2, 4 o 6), ver tabla más abajo.

Total: 11 escenarios × 10 réplicas = **110 `summary.xlsx`**. El experimento 0 se corrió con los settings 0, 1 y 2; los experimentos 1–8 solo con el setting 1 (baseline).

## Baseline (experimento 0)

Valores de `parameters/0/*.json`, comunes a las 10 réplicas salvo el sorteo de tasas:

| Parámetro | Valor baseline |
|---|---|
| Tasa de llegada de clientes (requests/h) | sorteada en ~[12, 15] (observado: 12.50–14.78) |
| Tasa de llegada de repartidores (drivers/h) | sorteada en ~[1, 2] (observado: 1.00–1.97) |
| Tiempo de conexión del repartidor (length of stay) | media 3 h, ancho 2 → uniforme [2, 4] h |
| β₀ del cliente (logit) | 5 |
| β₁ del cliente (logit) | media −1.1, ancho 0.2 → uniforme [−1.2, −1.0] |
| Radio de las casas | 5.0 |
| Cutoff de requests | 14.0 h |
| Tiendas | 5 fijas: (0,0), (±2,0), (0,±2) |

## Mapeo experimento → variación

| Carpeta | Parámetro variado | Valor en el experimento | Valor baseline | Interpretación |
|---|---|---|---|---|
| **0** | — (baseline) | — | — | Referencia; la sensibilidad a capacidad del vehículo se hace vía los settings 0/1/2 |
| **1** | Tasa de llegada de clientes | ~[8, 11] (obs. 8.02–10.55) | ~[12, 15] | **Menos demanda** de clientes |
| **2** | Tasa de llegada de clientes | ~[16, 19] (obs. 16.44–18.48) | ~[12, 15] | **Más demanda** de clientes |
| **3** | Tasa de llegada de repartidores | ~[0.5, 1] (obs. 0.51–0.92) | ~[1, 2] | **Menos oferta** de repartidores |
| **4** | Tasa de llegada de repartidores | ~[2, 3] (obs. 2.03–2.98) | ~[1, 2] | **Más oferta** de repartidores |
| **5** | Tiempo de conexión (LOS) | media 1.5 h, ancho 1 → [1, 2] h | [2, 4] h | Repartidores conectados **menos tiempo** |
| **6** | Tiempo de conexión (LOS) | media 5 h, ancho 2 → [4, 6] h | [2, 4] h | Repartidores conectados **más tiempo** |
| **7** | β₁ del cliente | media −0.9 → [−1.0, −0.8] | [−1.2, −1.0] | β₁ **menos negativo** → clientes **más flexibles** (mayor prob. de aceptar ventanas tardías) |
| **8** | β₁ del cliente | media −1.3 → [−1.4, −1.2] | [−1.2, −1.0] | β₁ **más negativo** → clientes **más exigentes** (menor prob. de aceptar ventanas tardías) |

Todo lo demás (β₀, radio, cutoff, tiendas) se mantiene igual al baseline en los 9 experimentos.

> **Nota sobre β₁:** en el modelo logit la utilidad es `1/(1+exp(−β₀ − β₁·fin_de_ventana))` con β₁ < 0, así que mientras más negativo β₁, más castiga el cliente las ventanas que terminan tarde.

> ⚠️ **Inconsistencia de nombres en los experimentos 7 y 8:** `data_analysis_utils.py` (`INSTANCE_NAMES`) llama al experimento 7 "Less customer beta_1" y al 8 "Greater customer beta_1" (interpretando la **magnitud** |β₁|: 0.9 < 1.3), mientras que `boxplots/Context.md` describe "Greater customer beta_1: between −0.8 and −1.0" (interpretando el **valor numérico**, que corresponde al experimento 7). Ambas fuentes se contradicen entre sí. Los valores reales verificados en los archivos de parámetros son los de la tabla de arriba: **exp 7 = β₁ ≈ −0.9 (clientes más flexibles), exp 8 = β₁ ≈ −1.3 (clientes más exigentes)**. Se recomienda usar nombres sin ambigüedad, p. ej. "More flexible customers (β₁=−0.9)" y "More demanding customers (β₁=−1.3)".

## Mapeo setting → configuración del simulador

Los settings corresponden a `scripts/simulation/v<setting>.py` y varían la **capacidad del vehículo (Q)**. En estos resultados solo se usaron 0, 1 y 2 (el experimento 0 con los tres; los demás solo con el 1):

| Setting | Capacidad del vehículo (Q) | Rol |
|---|---|---|
| **0** | 2 | "Less vehicle capacity" |
| **1** | 4 | **Baseline** |
| **2** | 6 | "Greater vehicle capacity" |

> Nota: en el código los settings también difieren en `HOURS_OF_DELAY_EQUIVALENT_TO_REJECTION` (coeficiente del penalizador de atraso), pero esto es **irrelevante en la práctica**: el problema usa *hard time windows* — el chequeo de factibilidad `_respect_HardTW` del allocator descarta toda inserción que llegue después del fin de la ventana, por lo que nunca hay entregas atrasadas y el penalizador de delay nunca se activa. La diferencia efectiva entre settings es únicamente Q. Existen además settings 3–5 en el código (v4: Q=1; v5: Q=1000), tampoco usados en estos resultados.

## Los 11 escenarios del paper

Combinando lo anterior, los escenarios que aparecen en los boxplots (`INSTANCE_NAMES`, clave `(experimento, setting)`):

| # | (exp, setting) | Nombre |
|---|---|---|
| 1 | (0, 1) | Baseline |
| 2 | (0, 0) | Less vehicle capacity (Q=2) |
| 3 | (0, 2) | Greater vehicle capacity (Q=6) |
| 4 | (1, 1) | Less customer arrival rate |
| 5 | (2, 1) | Greater customer arrival rate |
| 6 | (3, 1) | Less courier arrival rate |
| 7 | (4, 1) | Greater courier arrival rate |
| 8 | (5, 1) | Less courier stay time |
| 9 | (6, 1) | Greater courier stay time |
| 10 | (7, 1) | β₁ = −0.9 — clientes más flexibles (⚠️ nombrado "Less customer beta_1" en `data_analysis_utils.py`) |
| 11 | (8, 1) | β₁ = −1.3 — clientes más exigentes (⚠️ nombrado "Greater customer beta_1" en `data_analysis_utils.py`) |

## Procedencia de los datos

Cada corrida `(experimento, réplica, setting)` fue generada por `run_all_experiment_pipeline_profe.py` en el clúster: entrenamiento VFA (features HardTW, 15 000 episodios, mejor θ seleccionado evaluando cada 100 episodios sobre las realizaciones 15 200–15 300) y test de `vfa` y `semi-myopic` sobre las realizaciones **15 500–15 999** (500 episodios de test). Cada fila de `vfa.HardTW.xlsx` / `semi-myopic.xlsx` es una realización de test; `summary.xlsx` promedia esas 500 realizaciones y agrega min/max/desv. estándar del *Cost per request*.
