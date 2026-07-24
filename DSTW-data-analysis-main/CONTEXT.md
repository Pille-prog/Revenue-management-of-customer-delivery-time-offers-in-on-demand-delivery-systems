# CONTEXT — Glosario DSTW (análisis de resultados y paper)

Glosario del lenguaje usado en el análisis de resultados y en la redacción de la sección 6. Solo vocabulario; sin detalles de implementación.

| Término | Significado |
|---|---|
| **Myopic (M)** | Nombre en el paper de la política benchmark: minimiza costo inmediato esperado con probabilidad de aceptación logit real, costo futuro ≈ 0, sin postponement. En el código y los Excel aparece como `semi-myopic`. (El `myopic` del código —probabilidad de aceptación ingenua— es OTRA política y no aparece en los resultados.) |
| **VFA** | Política con aproximación lineal de la función de valor (features HardTW, RLS). En los Excel: `vfa.HardTW`. |
| **Experimento** (0–8) | Qué parámetro estructural de la instancia se varía respecto al baseline (ver `doc/mapeo_experimentos.md`). |
| **Réplica** (0–9) | Muestra independiente de un experimento: mismas cotas de parámetros, tasas re-sorteadas. Es el análogo de las "instances" del paper baseline. |
| **Setting** (0–2) | Capacidad del vehículo Q = 2/4/6. Único cambio efectivo entre settings: el problema es hard time windows, así que el penalizador de atraso nunca se activa. |
| **Escenario** | Par (experimento, setting) con nombre propio; 11 en total, 10 réplicas cada uno. |
| **Hard time windows** | Restricción de factibilidad: ninguna inserción puede llegar después del fin de la ventana. Consecuencias: 0 atrasos, 100% on-time, costo = solo rechazos, sin postponement. |
| **Desconexión de couriers (regla de participación)** | La hora de salida de cada courier es información privada del courier: la plataforma no la conoce ni la usa como estado. Se modela que el courier rechaza toda asignación que no pueda completar antes de irse — equivalente al filtro de factibilidad `fin de ruta < logout` del simulador. La VFA solo ve tiempo conectado y el largo máximo de turno; las conexiones futuras son totalmente desconocidas. |
