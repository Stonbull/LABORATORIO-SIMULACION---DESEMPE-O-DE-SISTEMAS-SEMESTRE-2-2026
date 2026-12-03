# Laboratorio clínico ambulatorio: simulación de colas con CIW

Trabajo 2 · INFB8091 Desempeño de Sistemas · UTEM · 2026-2

## Qué se modela
Red de 4 colas en serie, tiempos en minutos, dos clases de pacientes con prioridad (urgente > ambulatorio):

`Admisión (s=2) → Toma de muestras (s=3) → Análisis (s=1) → Validación (s=1)`

Elementos que impiden resolverlo con fórmulas de Jackson / M/M/s: servicios lognormales (no exponenciales), llegadas por tramos horarios con punta matinal, prioridades entre clases y reingreso a toma por repetición de muestra.

## Cumplimiento de los requisitos
| Requisito del enunciado | Evidencia en el proyecto |
|---|---|
| Proceso real modelado como colas y estaciones | Laboratorio clínico ambulatorio con 4 etapas y dos clases de pacientes |
| Al menos 2 colas en serie | Admisión → Toma → Análisis → Validación |
| Al menos una cola con s ≥ 3 | Toma de muestras con s=3; C además refuerza Toma en la punta |
| No resoluble con fórmulas simples | Servicios lognormales, llegadas por tramos, prioridades y reingreso por repetición |
| Justificar λ, μ, T, s y distribuciones | Tabla de parámetros, diseño de simulación, capacidad teórica y sensibilidad de supuestos (abajo) |
| Obtener e interpretar W, L, Wq, Lq, ρ | `results/base_por_nodo.csv` y tabla de resultados por nodo |
| Pruebas de carga y límites máximos | `run_sweep.py` (0,6× a 2,0×), límite de servicio 1,03 y capacidad de punta 1,25 |
| Analizar y proponer mejoras | Escenarios A, B y C con costos y re-simulación |
| Re-simular y concluir | `results/mejoras_*` y sección de conclusiones |

## Diseño de simulación
| Elemento | Valor | Justificación |
|---|---|---|
| Horizonte T | 12 días = 17.280 min | 1 día de calentamiento + 10 días analizados + 1 día de drenaje |
| Calentamiento | Día 0 | Elimina el estado inicial vacío; el sistema se vacía cada noche |
| Réplicas | 30 | IC95 con t de Student; el semiancho del P90 nominal es ±0,26 min |
| Semilla base | 20261202 | Resultados exactamente reproducibles |
| λ | 160 pacientes/día; perfil horario 07-15 | Punta 07-08 = 30 % = 48 pacientes/h |
| Clases | 15 % urgente / 85 % ambulatorio | Prioridad urgente > ambulatorio |
| Reingreso | 0,3 % de las muestras | Repetición de toma tras validación |
| s | 2 / 3 / 1 / 1 | Diseño del laboratorio; s=3 en Toma es requisito |
| Servicios | Lognormal(media, CV) | No exponenciales; medias y CV en la tabla de parámetros |

### Capacidad teórica en la hora punta
| Nodo | s | μ por servidor (pac/h) | Capacidad s·μ (pac/h) | Demanda 07-08 (pac/h) | Factor máximo |
|---|---|---|---|---|---|
| Admisión | 2 | 30,0 | 60,0 | 48 | **1,25** |
| Toma | 3 | 22,2 | 66,7 | 48 | 1,39 |
| Análisis | 1 | 70,0 | 70,0 | 48 | 1,46 |
| Validación | 1 | 100,0 | 100,0 | 48 | 2,08 |

Estimación fluida de la punta: μ = 60 / tiempo medio de servicio y factor = capacidad / 48. No incorpora variabilidad ni el desfase del flujo, por eso el límite simulado por P90 (1,03) es menor que el límite teórico de Admisión (1,25).

## Cómo reproducir
```bash
pip install -r requirements.txt
python validate.py        # M/M/3 vs Erlang C (3 cargas), M/G/3 vs Allen-Cunneen, conteos -> results/validacion.csv
python run_base.py        # escenario base, 30 réplicas, IC95                               -> results/base_*.csv
python run_sweep.py       # prueba de carga (0,6x a 2,0x)                                   -> results/sweep.csv + PNG
python mejoras.py         # re-simula Base, A, B y C con las mismas semillas (≈6 min; reanudable) -> results/mejoras_replicas.csv
python sens_analisis.py   # sensibilidad de C al factor de utilización del analizador       -> results/sens_analisis.csv
python sens_supuestos.py  # sensibilidad de Admisión/Validación/urgentes/CV y robustez A/C -> results/sens_*.csv/png
python analisis_mejoras.py  # IC95, diferencias pareadas, límites y gráficos                 -> results/mejoras_*.csv/png
python build_economia.py  # planilla económica con fórmulas                                 -> economia/economia_laboratorio.xlsx
```
Alternativa: `python run_all.py` ejecuta todo el pipeline en orden y se detiene si falla un paso.
Las semillas son fijas (`SEED_BASE` en `params.py`), así que los resultados se repiten exactamente. La caché de `mejoras.py` guarda una huella de `params.py`, `model.py`, `utils.py` y `mejoras.py`: si cambia alguno, la re-simulación se recalcula completa para no mezclar versiones.

Documentación de apoyo: `docs/prompts.md` (registro de prompts y flujo de trabajo), `docs/presentacion.md` (estructura y asignación de expositores), `docs/dialogo_presentacion.md` (guion hablado) y `presentacion/Presentacion_Trabajo_2_INFB8091.pptx` (17 slides). El repositorio incluye el PPTX y su PDF; la herramienta que genera el deck es local y no se versiona. La portada ya incluye a los integrantes y la sección 411; la slide 17 incluye la URL del repositorio. Queda revisar si el curso exige una plantilla oficial UTEM.

## Parámetros y su respaldo
| Parámetro | Valor | Estado | Fuente / nota |
|---|---|---|---|
| Servidores | 2 / 3 / 1 / 1 | Diseño | s=3 en toma de muestras (requisito) |
| Pacientes por día | 160 (punta 07-08 = 30 %) | SUPUESTO | Perfil horario también supuesto |
| Proporción de urgentes | 15 % | SUPUESTO | |
| Repetición de toma | 0,3 % | FUENTE | 1,93 a 3,20 errores preanalíticos por 1000 muestras: https://www.pubmed.gov/28934512/ |
| Admisión | media 2,0 min, CV 0,50 | SUPUESTO | Sin fuente aislada |
| Toma de muestras | media 2,7 min | FUENTE | 136,6 a 180,1 s de servicio: https://pmc.ncbi.nlm.nih.gov/articles/PMC8431132/ (Wu et al., 2021) |
| CV de la toma | 0,55 | SUPUESTO (conservador) | El estudio da mediana 6 min e IQR 4-8 para el tiempo total de servicio; un ajuste lognormal a ese IQR daría CV ≈ 0,26. Se usa 0,55 (SD ≈ IQR/1,2, aproximación normal) para no subestimar la variabilidad; aplicarlo a la toma es un supuesto. Ver limitaciones. |
| Análisis | media 0,857 min, CV 0,30 | FUENTE + SUPUESTO | 100 muestras/h nominal (Sysmex XN-1000, https://www.sysmex.com/US/en/products/hematology/xnseries/documents/xn-1000%20brochure.pdf) con factor de utilización 0,70 supuesto; CV supuesto; química no modelada |
| Validación | media 0,6 min, CV 0,50 | SUPUESTO | |
| Umbral de servicio | P90 ≤ 10 min | FUENTE (externa) | Meta de un estudio Lean en un hospital: https://www.pubmed.gov/19926584/ |
| Precios | arancel CLC 16-03-2026 | FUENTE | https://www.clinicalascondes.cl/Dev_CLC/media/Otros/pdfs/aranceles/2026/03/Aranceles-Web-CLC-Examenes-Laboratorio-20260318.pdf |
| Sueldos | ver hoja Supuestos | FUENTE parcial | https://www.chiletrabajos.cl/trabajo/3872495 ; https://www.chiletrabajos.cl/sueldos/asistente/laboratorio |
| Reactivos, arriendo, otros costos, costo empresa, mezcla de pagadores | ver hoja Supuestos | SUPUESTO | Sin fuente; ver hoja Sensibilidad |

`lognorm_params()` convierte media y CV a (μ, σ), porque `ciw.dists.Lognormal` recibe los parámetros de la normal subyacente (verificado por muestreo).

## Resultados (30 réplicas, IC95; ver `results/`)
- **Validación:** M/M/3 coincide con Erlang C en ρ, Wq, Lq, W y L en tres niveles de carga (ρ=0,4/0,8/0,9; 100 réplicas por nivel, todo dentro del IC95). M/G/3 con servicio lognormal difiere 1,8 % de la aproximación de Allen-Cunneen (fuera del IC95, pero es una aproximación, no una fórmula exacta). Los conteos de la red (pacientes/día, urgentes, repetición) coinciden con lo configurado.
- **Cuello de botella:** Admisión (ρ en hora punta 0,76 en la carga nominal; 0,98 con el doble de carga).
- **Límite de servicio:** el P90 de llegada a fin de toma es 9,55 ± 0,26 min en la carga nominal y supera 10 min con 1,1 veces la carga (11,09 min, ≈176 pacientes/día).
- **Límite por capacidad (teórico):** la punta de Admisión se satura sobre 1,25 veces la carga (60 pac/h de capacidad frente a 48 pac/h nominales).
- **Servicio después del cierre:** el indicador `horas_extra_min_dia` mide los minutos de servicio que terminan después de las 15:00 (0,84 min/día en carga nominal; 1,93 con el doble). Es la cola natural de quienes alcanzan a llegar antes del cierre, no implica extender la jornada del personal. La carga diaria cabe en la apertura y el problema es la concentración en la punta, no el volumen total.

### Resultados por nodo en la carga nominal (30 réplicas)
| Nodo | s | ρ apertura | ρ punta 07-08 | Wq (min) | W (min) | Wq P90 (min) | Lq | L | L punta |
|---|---|---|---|---|---|---|---|---|---|
| Admisión | 2 | 0,333 | 0,756 | 0,936 | 2,933 | 3,086 | 0,313 | 0,979 | 2,954 |
| Toma | 3 | 0,301 | 0,646 | 0,272 | 2,972 | 0,978 | 0,091 | 0,995 | 2,367 |
| Análisis | 1 | 0,286 | 0,593 | 0,324 | 1,181 | 1,062 | 0,109 | 0,395 | 0,917 |
| Validación | 1 | 0,201 | 0,406 | 0,046 | 0,646 | 0,109 | 0,015 | 0,216 | 0,450 |

Wq = espera media; W = tiempo medio en el nodo (espera + servicio); Lq y L = número medio en cola y en el nodo; L punta = promedio en 07-08. L y Lq se obtienen con la ley de Little (ver limitaciones). Admisión concentra la mayor espera y la mayor ocupación en la punta; Toma tiene más servidores y absorbe mejor el flujo.

## Mejoras y re-simulación (mismas semillas que el escenario base)
Escenarios (`ESCENARIOS` en `params.py`): **A** = 3.º servidor en Admisión de 07:00 a 09:00; **B** = 3.º servidor permanente en Admisión; **C** = A + 4.º servidor en Toma de 07:00 a 09:00.

| Indicador (30 réplicas, IC95) | Base | A | B | C |
|---|---|---|---|---|
| P90 llegada → fin de toma, carga nominal (min) | 9,55 ± 0,26 | 8,19 ± 0,12 | 8,06 ± 0,11 | 7,45 ± 0,06 |
| P90 con 1,2 veces la carga (min) | 13,59 ± 0,75 | 9,74 ± 0,29 | 9,73 ± 0,29 | 7,92 ± 0,11 |
| P90 con 1,5 veces la carga (min) | 31,86 ± 1,59 | 19,64 ± 1,38 | 19,20 ± 1,25 | 9,35 ± 0,21 |
| Límite de servicio (factor de carga, interpolado) | 1,03 (≈164 pac/día) | 1,22 (≈194) | 1,22 (≈195) | 1,57 (≈251) |
| Nodo con mayor espera en el camino del umbral | Admisión | Toma | Toma | Admisión |
| Costo incremental mensual (planilla) | 0 | $175.098 | $724.268 | $350.195 |
| Pacientes/día adicionales para pagar la mejora | 0 | 0,85 | 3,5 | 1,7 |

- **A frente a B:** la diferencia pareada es distinguible de forma consistente solo con 1,00 y 1,05 veces la carga (0,13 y 0,21 min); sobre 1,10 los IC95 incluyen el cero, salvo una diferencia aislada a 1,70 (1,35 ± 1,25 min; p ≈ 0,036 sin ajustar) que no sobrevive a la corrección por 15 comparaciones y no se interpreta como evidencia de superioridad. Con el mismo límite de servicio, A cuesta menos.
- **C frente a A:** C es mejor en todos los niveles de carga (diferencia pareada de −0,74 min con 1,0 y de −10,29 min con 1,5), con IC95 que no incluyen el cero.
- **Cuello de botella:** el umbral mide llegada → fin de toma, así que solo Admisión y Toma pertenecen a su camino; se identifica el nodo con mayor espera media en el primer nivel de carga que incumple. (La utilización en 07-08 subestima a los nodos posteriores por el desfase del flujo y no se usa para este diagnóstico.) Con C el límite lo vuelve a fijar Admisión, ya reforzada, con Toma muy cerca: los refuerzos tienen rendimientos decrecientes.
- **Análisis:** con C es el nodo con mayor espera global (3,0 min con 1,55 veces la carga y 5,1 con 1,7), pero queda fuera del camino del umbral: afecta el tiempo hasta el resultado, no hasta la toma. Depende del factor de utilización del analizador, que es un supuesto sin fuente (`sens_analisis.py`): con 1,5 veces la carga, la espera media en Análisis es 7,82 / 2,40 / 0,87 min para factores 0,6 / 0,7 / 0,8, mientras el P90 hasta la toma no cambia (9,36 / 9,35 / 9,28 min).
- **Margen:** en el límite de servicio, +$6,09 M mensuales con A, +$5,54 M con B y +$17,45 M con C respecto del base. Supone que hay demanda para llenar esa capacidad y que Análisis y Validación absorben el mayor volumen sin personal adicional; la simulación no modela la demanda.
- Los límites se interpolan linealmente sobre una grilla de cargas (resolución de 0,05 a 0,25 según el tramo) y se redondean a 2 decimales en la planilla.

## Sensibilidad de los supuestos (30 réplicas, mismas semillas)
Se varía un supuesto a la vez y se deja el resto en la base. El indicador es el P90 llegada → fin de toma; el umbral es 10 min. Resultados en `results/sens_supuestos.csv` y `results/sens_supuestos.png`.

| Supuesto | Valores probados | P90 (min) | ¿Cumple 10 min? |
|---|---|---|---|
| Tiempo medio de Admisión | 1,6 / 2,0 / 2,4 min | 7,91 / 9,55 / 15,05 | Sí / Sí / **No** |
| Tiempo medio de Validación | 0,48 / 0,60 / 0,72 min | 9,48 / 9,55 / 9,53 | Sí en todo el rango |
| Proporción de urgentes | 10 / 15 / 20 % | 9,56 / 9,55 / 9,64 | Sí en todo el rango |
| CV de Toma | 0,26 / 0,55 / 0,80 | 8,74 / 9,55 / 10,38 | Sí / Sí / **No** |

Admisión es el supuesto que más pesa: +20 % (2,4 min) lleva el P90 a 15,05 min y ρ punta a 0,855. Validación y el porcentaje de urgentes mueven el P90 menos de 0,1 min. El CV de Toma solo incumple en el escenario de estrés 0,80.

### Robustez de las mejoras frente a los supuestos críticos
Mismos 30 pares de réplicas y semillas; se comparan Base, A y C bajo los dos escenarios de estrés que rompen el umbral. Resultados en `results/sens_robustez.csv` y `results/sens_robustez.png`.

| P90 (min) | Base | A | C |
|---|---|---|---|
| Admisión 2,0 min | 9,55 | 8,19 | 7,45 |
| Admisión 2,4 min | 15,05 | 8,95 | 8,37 |
| CV de Toma 0,80 | 10,38 | 9,05 | 8,05 |

A mantiene el umbral en ambos escenarios de estrés y C conserva más holgura. La recomendación de A no depende de que Admisión sea exactamente 2,0 min: incluso con 2,4 min queda en 8,95 min. La sensibilidad es univariada; no se evaluó la combinación simultánea de ambos escenarios de estrés, para la cual C es la alternativa con más margen.

## Viabilidad económica (carga nominal)
| Concepto | CLP/mes |
|---|---|
| Ingresos | $59.945.600 |
| Personal (con costo empresa) | $6.371.338 |
| Reactivos e insumos | $17.983.680 |
| Arriendo y servicios | $4.000.000 |
| Otros costos | $8.991.840 |
| Costos totales | $37.346.858 |
| **Margen mensual** | **$22.598.743 (37,7 %)** |
| Punto de equilibrio | 50,3 pacientes/día |

Supuestos: 22 días hábiles/mes; ticket $17.030 (hemograma + glicemia + perfil lipídico, 100 % Fonasa); 2 personas en Admisión, 3 en Toma y 2 tecnólogos médicos; costo empresa 1,25; reactivos 30 % del ingreso; otros costos 15 %. El detalle, las fórmulas y la sensibilidad están en `economia/economia_laboratorio.xlsx`. Con 160 pacientes/día los ingresos cubren sueldos y operación y dejan margen; el punto de equilibrio es 50,3 pacientes/día.

## Presentación
`presentacion/Presentacion_Trabajo_2_INFB8091.pptx` contiene 17 slides en 16:9 con el logo y la paleta institucional UTEM (azul `#004EAA`, verde `#78BF26`, azul oscuro `#0B2341`). Cubre los cuatro puntos exigidos: problema, decisiones de diseño, evidencia de cumplimiento y justificación de supuestos/cálculos. Incluye tablas de W/L/Wq/Lq/ρ, validación, límites de carga, comparación pareada A-B, sensibilidad de supuestos, economía y limitaciones.

La presentación se entrega en PPTX y en PDF (`presentacion/Presentacion_Trabajo_2_INFB8091.pdf`). La herramienta que genera el deck es local y no se versiona, para que el repositorio contenga solo código, resultados y entregables. La portada y el cierre ya incluyen los nombres, la sección 411 y la URL del repositorio. El guion hablado está en `docs/dialogo_presentacion.md`; la asignación de expositores y las preguntas probables, en `docs/presentacion.md`.

## Conclusiones y recomendación
- El escenario base cumple el umbral estricto en carga nominal (P90 9,55 min < 10), pero con poco margen: a 1,1× ya lo incumple (11,09 min).
- El cuello de botella es **Admisión** en la punta; Toma, Análisis y Validación tienen holgura en la carga nominal.
- **A es la mejor relación costo/beneficio:** alcanza el mismo límite que B (1,22) con una inversión de $175.098/mes, cerca de una cuarta parte del costo de B. B no se justifica.
- **C es la mejor opción si se espera crecimiento:** límite 1,57 y P90 9,35 min a 1,5×, pero cuesta el doble que A y traslada la presión a Toma/Análisis. A 1,55×, Análisis ya es el nodo con mayor espera global (3,0 min), aunque fuera del camino del umbral hasta la toma.
- **Recomendación:** implementar A ahora (3.er servidor en Admisión de 07:00 a 09:00), monitorear la demanda y reevaluar C si esta supera ~1,2× o si se exige más holgura. Si el volumen sigue creciendo, el siguiente cuello es Análisis: evaluar un segundo analizador.
- **Economía:** el margen base es $22,6 M/mes; A se paga con 0,85 pacientes/día adicionales y, en el límite de servicio, aporta +$6,09 M/mes.

## Limitaciones declaradas
- La utilización promedio de apertura (ρ_apertura) no llega a 0,95 ni con 2,0 veces la carga, por lo que el criterio de saturación `ρ_apertura ≥ 0,95` fijado en `run_sweep.py` no se activa: la señal útil es ρ en la hora punta y el P90.
- El criterio literal de la fuente (P90 en el nodo Toma ≤ 10 min) nunca se incumple, porque Admisión limita el flujo hacia Toma. Por eso el criterio principal es el estricto (llegada a fin de toma).
- L y Lq se calculan con la ley de Little, no por integración temporal.
- Costos de reactivos, arriendo, cargas y mezcla de pagadores no tienen fuente: el margen es preliminar.
- El CV de la toma (0,55) es un supuesto conservador: un ajuste lognormal al IQR de la fuente daría ≈ 0,26. Con 0,80 el base incumple (P90 10,38); A queda en 9,05 y C en 8,05.
- El tiempo medio de Admisión (2,0 min) es el supuesto más crítico: con 2,4 min (+20 %) el base se va a 15,05 min; A lo mantiene en 8,95 y C en 8,37. La sensibilidad es univariada: no se evaluó la combinación simultánea de ambos escenarios de estrés.
- Sin turnos de personal ni fallas de equipos; tampoco se modelan no-shows, abandono de cola (reneging) ni variación por día de la semana.
