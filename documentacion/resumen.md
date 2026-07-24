# Descripción del Problema

---

## 1. Contexto general

Se estudia un sistema de entrega a domicilio en el que una plataforma actúa como intermediaria entre clientes que realizan pedidos y conductores independientes que los entregan. El sistema opera en tiempo continuo durante un horizonte de 14 horas. Los pedidos y los conductores llegan y se van de forma aleatoria a lo largo del día, sin que la plataforma pueda anticipar con certeza cuándo ocurrirá cada evento.

El problema central es el siguiente: cada vez que llega un pedido, la plataforma debe decidir, de manera inmediata, qué **ventana de tiempo de entrega** ofrecer al cliente —o si no ofrecer ninguna. La ventana de tiempo es un intervalo `[inicio, fin]` que indica en qué período el cliente puede esperar recibir su pedido. Si el cliente acepta la ventana, el pedido se incorpora al plan de rutas de los conductores activos. Si el cliente la rechaza, o si la plataforma decide no ofrecer ninguna, el pedido se pierde y la plataforma incurre en una penalización.

La dificultad del problema radica en que estas decisiones deben tomarse **en tiempo real, con información incompleta, y con consecuencias que se extienden al futuro**: ofrecer una ventana de tiempo a un cliente compromete la disponibilidad de los conductores para atender pedidos que aún no han llegado. Por ello, el problema es inherentemente **dinámico y estocástico**.

---

## 2. Entidades del sistema

El sistema está compuesto por cuatro entidades fundamentales.

**Tiendas.** Hay un conjunto fijo de tiendas ubicadas en posiciones conocidas del plano. Cada pedido está asociado a una tienda específica: el conductor debe pasar primero por esa tienda a retirar el producto antes de entregarlo al cliente.

**Clientes y pedidos.** Cada pedido proviene de un cliente con un hogar en una ubicación aleatoria. El cliente tiene preferencias privadas sobre cuán tarde puede recibir su pedido, capturadas por parámetros individuales desconocidos para la plataforma en el momento de la decisión. El cliente acepta o rechaza la ventana ofrecida según estas preferencias.

**Conductores.** Los conductores son trabajadores independientes que se conectan y desconectan de la plataforma de forma aleatoria a lo largo del día. Cuando un conductor se conecta, queda disponible para recibir asignaciones de entrega. La ruta de cada conductor es un plan ordenado de paradas (tiendas y hogares) que debe seguir para completar sus entregas.

**La plataforma.** Observa en tiempo real qué conductores están activos, cuál es el estado de las rutas, y cuándo llegan nuevos pedidos. Es quien toma todas las decisiones de asignación. La plataforma no sabe cuando los conductores se desconectarán.

---

## 3. Procesos estocásticos: cómo llegan pedidos y conductores

Todos los eventos del sistema son aleatorios. Tanto los pedidos como los conductores llegan según **procesos de Poisson**, lo que implica que los tiempos entre eventos sucesivos son variables aleatorias independientes con distribución exponencial.

### 3.1 Llegada de pedidos

Los pedidos llegan según un proceso de Poisson con tasa λ_r (pedidos por hora), durante las primeras 14 horas del día. El tiempo entre dos pedidos consecutivos se distribuye como:

```
tiempo_entre_pedidos ~ Exponencial(1 / λ_r)
```

El número total de pedidos en un episodio es aleatorio, con valor esperado λ_r × 14. En el escenario base, λ_r se sortea de forma uniforme entre 12 y 15 pedidos por hora, dando en promedio entre 168 y 210 pedidos por episodio.

Cada pedido tiene asociado:
- Una **tienda** asignada aleatoriamente con probabilidad uniforme entre las tiendas disponibles.
- Un **hogar** cuya ubicación se genera uniformemente sobre el área de un disco de radio 5 unidades centrado en el origen. La distribución es uniforme en área (no en radio), generando una dispersión geográfica realista de los clientes.

### 3.2 Llegada y desconexión de conductores

Los conductores se conectan a la plataforma según un proceso de Poisson independiente con tasa λ_d (conductores por hora). El tiempo entre dos conexiones sucesivas se distribuye como:

```
tiempo_entre_conexiones ~ Exponencial(1 / λ_d)
```

En el escenario base, λ_d se sortea uniformemente entre 1.0 y 2.0 conductores por hora. Además, hay siempre un conductor ya conectado al inicio del episodio (tiempo 0).

Una vez conectado, cada conductor permanece activo durante un tiempo aleatorio sorteado de una distribución **uniforme**:

```
duración_de_estadía ~ Uniforme(mean - width/2,  mean + width/2)
tiempo_de_desconexión = tiempo_de_conexión + duración_de_estadía
```

En el escenario base, la duración media es de 3 horas con un ancho de intervalo de 2 horas, resultando en estadías que van entre 2 y 4 horas. La plataforma **no conoce** el tiempo de desconexión de un conductor: solo sabe cuánto tiempo lleva conectado, pero no cuánto le queda.

---

## 4. El proceso de decisión

Cada vez que llega un pedido, la plataforma enfrenta una decisión en tres etapas.

### 4.1 Generación de ventanas de tiempo candidatas

La plataforma genera un conjunto de ventanas de tiempo `[inicio, fin]` candidatas, que representan las posibles promesas de entrega que podría hacerle al cliente. Las ventanas tienen distintos anchos y distintos instantes de inicio, siempre a partir del tiempo actual. El rango máximo de las ventanas está acotado por el tiempo máximo de estadía de un conductor (hasta 4 horas en el escenario base).

### 4.2 Evaluación de cada ventana

Para cada ventana candidata, la plataforma evalúa si es posible insertarla de manera factible en alguna de las rutas de los conductores activos, considerando:

- **Capacidad**: el conductor no puede transportar más pedidos simultáneos de los permitidos (4 en el escenario base).
- **Horario**: la ruta completa, incluyendo la nueva entrega, debe terminar antes de que el conductor se desconecte. Dado que la desconexión es incierta, el sistema usa el máximo teórico de duración de estadía como cota.
- **Ventanas de tiempo**: el conductor debe llegar al hogar del cliente antes de que venza la ventana ofrecida.

Para cada inserción factible, la plataforma calcula un **costo inmediato** que refleja el aumento en el tiempo de delay acumulado de la ruta al incorporar el nuevo pedido.

### 4.3 Selección de la ventana a ofrecer

La plataforma selecciona la ventana y la inserción que minimizan el **costo esperado total**, ponderando:

1. La **probabilidad de que el cliente acepte** la ventana ofrecida.
2. El **costo de que acepte**: el costo inmediato de la inserción más una estimación del costo futuro desde el estado resultante.
3. El **costo de que rechace**: la penalización por rechazo más una estimación del costo futuro desde el estado sin la inserción.

Si ninguna ventana resulta en un costo esperado menor que el costo de rechazar directamente, la plataforma no ofrece ninguna ventana y cobra igualmente la penalización por rechazo.

---

## 5. Modelo de aceptación del cliente: el logit

La probabilidad de que un cliente acepte una ventana de tiempo ofrecida se modela mediante un **modelo logit**. Cada cliente tiene dos coeficientes privados β₀ y β₁, sorteados al generar la instancia:

```
β₀ ~ Uniforme(5, 5)          (constante, igual para todos los clientes)
β₁ ~ Uniforme(−1.2, −1.0)   (varía entre clientes)
```

Cuando se ofrece una ventana `[inicio, fin]`, la utilidad que el cliente le asigna es:

```
U = 1 / (1 + exp(−β₀ − β₁ · (fin − tiempo_actual)))
```

Donde `fin − tiempo_actual` es el número de horas desde ahora hasta que vence la ventana. La utilidad U es una probabilidad: crece cuando la ventana es más cercana (β₁ < 0 penaliza ventanas lejanas) y es mayor para clientes con β₀ más alto.

El cliente **acepta** la ventana si su utilidad supera un umbral idiosincrático personal:

```
acepta   si   U  >  1 − p_i
```

Donde p_i es la "probabilidad de aceptación base" del cliente i, sorteada independientemente de Uniforme(0, 1). Un cliente con p_i cercano a 1 tiene umbral bajo y acepta casi cualquier ventana; uno con p_i cercano a 0 tiene umbral alto y rechaza incluso ventanas cercanas.

La combinación de β₁ y p_i produce una diversidad realista de comportamientos: algunos clientes son tolerantes y aceptan entregas tardías, otros son exigentes y solo aceptan ventanas muy próximas.

**Asimetría de información crítica**: la plataforma **no conoce** los valores individuales de β₁ ni p_i de cada cliente en el momento de la decisión. Solo conoce los **promedios** de β₀ y β₁ sobre todos los clientes de la realización (calculados al generar el episodio). Con esos promedios estima la probabilidad de aceptación al evaluar cada ventana candidata, sabiendo que hay incertidumbre sobre la respuesta real del cliente.

---

## 6. Estructura de costos

El sistema acumula costos de dos tipos a lo largo del episodio.

**Penalización por rechazo.** Cada vez que un pedido no se entrega —ya sea porque el cliente rechazó la ventana, porque la plataforma no pudo ofrecer ninguna, o porque no había conductores disponibles— se incurre en una penalización constante c_r. Esta penalización representa la pérdida de revenue por no poder atender al cliente.

**No existe costo por delay.** El problema es hard time window, por lo que no puede existir una penalización por llegar tarde.
```

El objetivo de la plataforma es minimizar la suma total de penalizaciones a lo largo del episodio.

---
## 7. Información disponible e información oculta

Este punto es central para entender la dificultad del problema. En cada instante de decisión, la plataforma observa:

- Las posiciones actuales de todos los conductores activos.
- El estado completo de las rutas de cada conductor (paradas pendientes, tiempos de llegada programados, holguras respecto a ventanas).
- El tiempo actual y el tiempo restante hasta el corte de llegada de pedidos.
- Los promedios de β₀ y β₁ de la realización (no los valores individuales).

Sin embargo, la plataforma **no conoce**:

| Información oculta | Por qué importa |
|---|---|
| Cuándo llegará el próximo pedido
| Cuántos pedidos llegarán en total | No sabe si conviene aceptar ahora o esperar |
| A qué tienda irá cada pedido futuro | No puede anticipar conflictos de routing |
| El β₁ individual de cada cliente | No sabe con certeza si el cliente aceptará la ventana |
| La p_i individual de cada cliente | El umbral de aceptación real es desconocido hasta que se produce |
| Cuándo se desconectará cada conductor | El logout_time es aleatorio y no se revela hasta que ocurre |

La incertidumbre sobre el tiempo de desconexión de los conductores es especialmente crítica: un conductor podría retirarse en 20 minutos o en 3 horas, y la plataforma debe comprometer rutas sin saber cuánto tiempo tendrá disponible ese recurso. La única información disponible es cuánto tiempo lleva conectado el conductor, que sirve como proxy imperfecto de cuánto tiempo le resta.

---

## 8. Políticas de decisión

Se evalúan dos políticas que difieren en cómo estiman el costo de las decisiones futuras.

### 8.1 Política Semi-myopic

La política semi-myopic ignora completamente los costos futuros: supone que el valor del estado resultante de cualquier acción es cero. En consecuencia, al evaluar cada ventana candidata compara únicamente el costo inmediato de la inserción (el aumento de delay en la ruta) contra la penalización por rechazo. Aun así, la política no es puramente greedy: pondera estos costos por la probabilidad estimada de aceptación del cliente (usando los betas promedio de la realización), seleccionando la ventana que minimiza el costo esperado en el momento.

Esta política no requiere entrenamiento y sirve como **referencia de comparación**. Su limitación es estructural: al no considerar consecuencias futuras, puede comprometer recursos de conductor de forma miope, degradando el desempeño en episodios de alta demanda.

### 8.2 Política VFA (Value Function Approximation)

La política VFA incorpora una estimación del costo futuro mediante una función de valor aprendida. La función de valor aproxima cuánto costará el futuro del episodio dado el estado actual del sistema. Se representa como una función lineal del estado:

```
V̂(estado) = θ₀ + θ₁·φ₁ + θ₂·φ₂ + ... + θ₈·φ₈
```

Donde φ₁, ..., φ₈ son características (features) extraídas del estado actual y θ es un vector de pesos aprendido. Las características capturan aspectos como el tiempo restante hasta el corte de demanda, la holgura total de las rutas respecto a las ventanas comprometidas, el número de conductores activos, la carga de trabajo por conductor, el tiempo total de viaje comprometido, y un índice de qué tan cerca está cada conductor de su máximo teórico de estadía.

Al evaluar una ventana candidata, la política compara:
- **Costo de rechazar**: penalización constante + V̂(estado sin inserción).
- **Costo esperado de aceptar**: costo inmediato + V̂(estado con inserción), ponderado por la probabilidad estimada de aceptación.

Selecciona la ventana que minimiza el costo marginal esperado respecto al estado actual.

**Aprendizaje.** Los pesos θ se aprenden mediante **Mínimos Cuadrados Recursivos (RLS)** en línea, episodio a episodio. Al final de cada episodio de entrenamiento, la política observa cuánto costó realmente el futuro desde cada estado en que tomó una decisión, y actualiza θ para que V̂ se aproxime mejor a ese costo real en el futuro. El proceso de actualización del RLS ajusta θ con cada observación sin necesidad de almacenar todos los datos históricos:

```
θ ← θ − H · φᵀ · (V̂(estado) − costo_futuro_real)
```

Donde H es una matriz que pondera la actualización según la confianza acumulada en cada dirección del espacio de features. La política se entrena durante 15.000 episodios antes de ser evaluada.

---

## 9. Resumen de la estructura estocástica del problema

Para un lector que desee entender la estructura probabilística completa del problema:

| Variable aleatoria | Distribución | Conocida por la política |
|---|---|---|
| Tiempo entre pedidos | Exponencial(1/λ_r) | No (λ_r es fijo, pero los tiempos son inciertos) |
| Tienda de cada pedido | Uniforme discreta sobre N tiendas | No (se revela al llegar el pedido) |
| Ubicación del hogar | Uniforme sobre disco de radio 5 | No (se revela al llegar el pedido) |
| β₁ de cada cliente | Uniforme(−1.2, −1.0) | Solo el promedio de la realización |
| p_i de cada cliente | Uniforme(0, 1) | No |
| Tiempo entre conexiones de conductores | Exponencial(1/λ_d) | No |
| Duración de estadía de conductor | Uniforme(2, 4) horas | No (solo el máximo teórico) |
| Respuesta del cliente | Bernoulli con prob. logit | No (se revela tras ofrecer la ventana) |

La política VFA aprende a tomar decisiones robustas bajo esta incertidumbre masiva, usando únicamente la información observable del estado actual del sistema para estimar el costo futuro esperado.



Cuales son las etapas de decisiones, cuales son las incertidumbres.
1 Cómo explico que estamos ofreciendo las ventanas a los conductores y nos responden en mili segundos.
2 Necesito entender el MDP y cómo funcionan las decisiones.
3 Que beta utilizamos? Usamos el promedio no el del cliente? El beta promedio es lo mejor que podemos tomar? Dado que, es una exponencial.