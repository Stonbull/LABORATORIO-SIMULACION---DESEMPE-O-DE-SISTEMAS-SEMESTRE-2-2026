# Bitácora del proyecto y registro de uso de IA

**Trabajo 2 — INFB8091 Desempeño de Sistemas**
Sección 411 · Semestre 2-2026 · Facultad de Ingeniería, UTEM

**Integrantes:** Sebastián Antileo, Juan Delgado, Gabriel García y Alexander Riveros.

**Repositorio:** https://github.com/Stonbull/LABORATORIO-SIMULACION---DESEMPE-O-DE-SISTEMAS-SEMESTRE-2-2026

**Última actualización:** 3 de diciembre de 2026.
**Estado:** documentación técnica completa; revisión del grupo y push pendientes.

Este documento ordena el proceso del trabajo: qué se decidió, con qué evidencia, qué
apoyo de IA se utilizó y qué queda por revisar. No es una transcripción completa de la
conversación. Los prompts 1–10 se conservan como resumen; los prompts 11–13 son
literales de la sesión de revisión; los prompts 14–20 se registran como resumen de las
instrucciones posteriores. El tipo se indica en la tabla.

La regla del registro es simple: **no atribuir al grupo acciones que no estén respaldadas
por el repositorio o por esta bitácora**. Lo que está pendiente se marca como pendiente.

---

## 1. Resumen del proyecto

Se modela un laboratorio clínico ambulatorio con cuatro etapas en serie: Admisión →
Toma de muestras → Análisis → Validación. La demanda nominal es de 160 pacientes/día,
con 48 llegadas entre 07:00 y 08:00, 15% de casos urgentes y 0,3% de repeticiones de
toma. El criterio de servicio es que el P90 de llegada a fin de toma sea ≤ 10 minutos.

El sistema se simula con CIW porque combina servicios lognormales, llegadas por tramos,
prioridades y reingreso, condiciones que no cubren las fórmulas simples de Jackson o
Erlang C. El motor se valida contra M/M/3, Erlang C, M/G/3 y Allen-Cunneen. Luego se
comparan tres mejoras:

- **A:** tercer servidor en Admisión de 07:00 a 09:00.
- **B:** tercer servidor en Admisión permanente.
- **C:** A más un cuarto servidor en Toma de 07:00 a 09:00.

La recomendación técnica es **A**: iguala el límite de B a un cuarto del costo. C queda
como opción si la demanda crece. La sensibilidad muestra que Admisión es el supuesto
crítico: con 2,4 minutos de media, el base incumple, pero A se mantiene bajo 10 minutos.

---

## 2. Aportes del grupo

| Ámbito | Aporte documentado | Evidencia |
|---|---|---|
| Encargo | Entregó el enunciado y la rúbrica, y definió el objetivo académico. | Prompt 1 |
| Caso | Eligió el laboratorio clínico entre las alternativas propuestas. | Prompt 3; `README.md` |
| Alcance | Aprobó el diseño de cuatro etapas y pidió continuar con la implementación. | Prompts 7–8; `params.py` |
| Mejoras | Aprobó explorar A y B, y pidió un tercer escenario C. | Prompts 9–10; `params.py` |
| Supuestos | Aprobó agregar la sensibilidad de Admisión, Validación, urgentes y CV de Toma, y la robustez de A/C. | Prompt 17; `sens_supuestos.py` |
| Presentación | Aportó nombres, sección 411 y URL del repositorio; pidió un guion hablado con reparto. | Prompt 18; `presentacion/*` |
| Publicación | Definió que el push a GitHub lo realizaría el propio grupo. | Sesión de cierre |
| Revisión | Lectura crítica, verificación de cifras y ensayo: **pendiente**. | Sección 9 |

---

## 3. Apoyo de IA

| Ámbito | Apoyo utilizado | Dónde se ve |
|---|---|---|
| Código | Implementación del modelo CIW, scripts de simulación, validación, barrido, mejoras y sensibilidad. | `model.py`, `validate.py`, `run_*.py`, `mejoras.py`, `sens_*.py` |
| Datos | Búsqueda de fuentes públicas y formulación de supuestos para los parámetros sin medición directa. | `README.md`, `params.py` |
| Cálculo | Ejecución del pipeline, análisis pareado, intervalos de confianza y límites de servicio. | `results/`, `analisis_mejoras.py` |
| Economía | Construcción de la planilla, P&L, punto de equilibrio y sensibilidad. | `build_economia.py`, `economia/*.xlsx` |
| Documentación | Borradores de README, guion, prompts y comentarios técnicos. | `README.md`, `docs/*` |
| Presentación | Generación del deck, figuras y PDF a partir de los resultados. | `presentacion/*` |
| Verificación | Ejecución completa del pipeline, contraste con el README y corrección de inconsistencias. | Sección 7 |
| Git | Commits locales, `.gitignore` y ZIP de revisión. | Repositorio local |

El grupo conserva la responsabilidad sobre el alcance, la aprobación de hitos, la
revisión final y la defensa oral. La IA se usó como apoyo técnico y de redacción, no como
sustituto de la autoría.

---

## 4. Hitos y decisiones

| Fase | Decisión o hito | Evidencia | Estado |
|---|---|---|---|
| Problema | Laboratorio clínico ambulatorio, cuatro etapas, punta 07:00–08:00. | `README.md` | Definido |
| Diseño | Red en serie con s = 2/3/1/1, prioridades urgente/ambulatorio, reingreso y servicios lognormales. | `model.py`, `params.py` | Implementado |
| Parámetros | λ = 160/día; 15% urgentes; 0,3% reingreso; Toma 2,7 min; Validación 0,6 min; umbral 10 min. | `params.py`, `README.md` | Documentado |
| Capacidad | Admisión limita la punta a 1,25×; el límite de servicio simulado es 1,03×. | `README.md`, `run_sweep.py` | Verificado |
| Validación | M/M/3 dentro del IC95 en ρ = 0,4/0,8/0,9; M/G/3 a 1,8% de Allen-Cunneen. | `validate.py`, `results/validacion.csv` | Verificado |
| Base | P90 = 9,55 ± 0,26 min; ρ de Admisión en punta = 0,76. | `run_base.py`, `results/` | Verificado |
| Mejoras | A: $175.098/mes, límite 1,22; B: $724.268/mes, límite 1,22; C: $350.195/mes, límite 1,57. | `mejoras.py`, `analisis_mejoras.py` | Verificado |
| A vs B | B no muestra superioridad estadística robusta; cuesta $549 mil más al mes. | `results/analisis_mejoras.csv` | Verificado |
| Economía | Ingresos $59,9 M/mes; margen $22,6 M/mes (37,7%); equilibrio 50,3 pacientes/día. | `economia/economia_laboratorio.xlsx` | Verificado en planilla |
| Sensibilidad | Admisión es el supuesto crítico; A resiste Admisión 2,4 min y CV de Toma 0,80. | `results/sens_*.csv` | Verificado |
| Presentación | Deck de 17 slides y PDF de 17 páginas. | `presentacion/*` | Generado; revisión pendiente |
| Publicación | Repositorio local limpio; `origin` configurado; push pendiente. | Git local | Pendiente del grupo |

---

## 5. Decisiones que conviene poder defender

| Pregunta | Respuesta corta | Respaldo |
|---|---|---|
| ¿Por qué un laboratorio clínico? | Cuatro etapas en serie, punta matinal clara y parámetros justificables con fuentes públicas. | `README.md` |
| ¿Por qué no Jackson o Erlang C? | Servicios lognormales, llegadas por tramos, prioridades y reingreso rompen los supuestos. | `README.md`, `model.py` |
| ¿Por qué 30 réplicas y 12 días? | Equilibrio entre precisión del P90 y costo computacional; semillas fijas para comparar. | `params.py` |
| ¿Por qué el CV de Toma es 0,55? | Es conservador: un ajuste lognormal al IQR 4–8 daría ≈ 0,26. Se mantiene para no subestimar el riesgo. | `README.md` |
| ¿Por qué A y no B? | Igualan el límite de servicio (1,22), pero A cuesta 24% de B. | `analisis_mejoras.py` |
| ¿Por qué no C? | Comprar holgura para crecer cuesta el doble; se reevalúa si la demanda supera ~1,2×. | `README.md`, `results/` |
| ¿Qué pasa si Admisión demora más? | Con 2,4 min el base sube a 15,05; A queda en 8,95 y C en 8,37. | `sens_supuestos.py` |
| ¿Qué no modela? | No-shows, reneging, turnos, fallas de equipos, demanda endógena y costos definitivos. | `README.md`, deck |

---

## 6. Registro de prompts

| # | Tipo | Prompt o instrucción | Objetivo | Acciones principales | Evidencia |
|---|---|---|---|---|---|
| 1 | Resumen | Entrega del enunciado y la rúbrica; solicitud de ayuda para interpretar el trabajo. | Entender el encargo | Resumen de requisitos y criterios de la rúbrica | `README.md` |
| 2 | Resumen | Petición de ideas de sistemas que cumplieran la estructura requerida. | Elegir un sistema | Lista de sistemas candidatos con su estructura de colas | Decisión en `README.md` |
| 3 | Resumen | Elección del laboratorio clínico como caso de estudio. | Aterrizar el caso | Fuentes de parámetros; dos límites: saturación y umbral de servicio | `README.md`, `params.py` |
| 4 | Resumen | Búsqueda de datos: arancel, remuneraciones, rendimiento del analizador y tiempos de toma. | Conseguir parámetros | Fuentes públicas y supuestos documentados | `README.md`, planilla |
| 5 | Resumen | Comparación de sistemas según disponibilidad de datos. | Evaluar alternativas | Comparación de acceso a datos | Decisión documentada |
| 6 | Resumen | Restricción: no se puede medir en un lugar físico. | Resolver la falta de terreno | Recomendación de laboratorio acotado; verificación de CIW y lognormal | `model.py`, `validate.py` |
| 7 | Resumen | Aprobación para implementar la primera versión. | Pasar al código | Planilla económica, código base, validación y barrido | `build_economia.py`, `validate.py`, `run_sweep.py` |
| 8 | Resumen | Aprobación para cerrar la primera versión. | Consolidar resultados | Resultados y empaquetado | `results/` |
| 9 | Resumen | Aprobación para proponer mejoras A y B. | Explorar alternativas | Escenarios A y B; re-simulación con las mismas semillas | `params.py`, `mejoras.py` |
| 10 | Resumen | Solicitud de un tercer escenario y análisis adicionales. | Explorar una mejora más | Escenario C; grilla refinada; cuello de botella; sensibilidad al analizador | `params.py`, `analisis_mejoras.py`, `sens_analisis.py` |
| 11 | Literal | "Buenas, puedes ver este proyecto sobre simulación, puedes correrlo y decirme que tal funciona?" | Verificar que el proyecto funciona | Instalación de Python/venv, ejecución del pipeline, contraste con el README y detección de inconsistencias | `results/`, `economia/` |
| 12 | Literal | "Claro, seria genial si corrigieses lo que encontraste" | Corregir hallazgos | Ajustes de README, CV de Toma, horas extra, `main` guards, huella de caché y validación en 3 cargas | `README.md`, `mejoras.py`, `validate.py`, `analisis_mejoras.py`, `sens_analisis.py` |
| 13 | Literal | "Genial, ahora, conociendo el enunciado y la rubrica con la que se evaluara el trabajo, hay algo que esta faltando?" | Auditar contra enunciado y rúbrica | Checklist de requisitos, tablas de λ/μ/T/s y W/L/Wq/Lq/ρ, viabilidad económica y conclusiones | `README.md`, este archivo |
| 14 | Resumen | Construir la presentación real, no solo el guion. | Tener un entregable expositivo | Deck inicial de 16 slides en 16:9 con logo y paleta UTEM; tablas y gráficos desde `results/`; luego 17 slides con la sensibilidad | `presentacion/*.pptx`, `presentacion/*.pdf` |
| 15 | Resumen | Revisar el deck slide por slide. | Evitar desbordes y errores de lectura | Conversión a PDF/PNG con LibreOffice, inspección visual y ajustes | `presentacion/*.pdf`; revisión local |
| 16 | Resumen | Dejar el deck integrado y el repositorio limpio. | Evitar archivos de trabajo versionados | Separación del generador del deck; README y guion actualizados | `README.md`, `docs/presentacion.md`, `.gitignore` |
| 17 | Resumen | Agregar sensibilidad de Admisión, Validación, % de urgentes y CV de Toma, y robustez de A/C. | Blindar los supuestos sin fuente | 12 casos univariados y 9 de robustez con 30 réplicas; nueva slide y documentación | `sens_supuestos.py`, `results/sens_*.csv/png`, `presentacion/*` |
| 18 | Resumen | Cargar nombres y sección 411, y generar un guion hablado con reparto. | Personalizar el deck y preparar la exposición | Nombres y sección en portada/cierre; guion con tiempos, transiciones y preguntas | `presentacion/*`, `docs/dialogo_presentacion.md` |
| 19 | Resumen | Configurar el remoto, cargar la URL en la slide 17 y corregir la copia desde el PDF. | Dejar el repositorio publicable | `origin` configurado; URL en una línea y enlace clickeable; PDF regenerado | `presentacion/*`, Git local |
| 20 | Resumen | Rehacer este registro como bitácora del proyecto. | Documentar el proceso con honestidad | Fases, aportes del grupo, apoyo de IA, evidencia y pendientes | `docs/prompts.md` |

---

## 7. Verificación técnica

| Comando o revisión | Resultado |
|---|---|
| `python run_all.py` | Pipeline completo sin errores; regenera resultados, figuras y planilla. El deck se genera aparte con el script local no versionado. |
| `python validate.py` | 19 filas; M/M/3 dentro del IC95 en ρ = 0,4/0,8/0,9; M/G/3 a 1,8% de Allen-Cunneen. |
| `python run_base.py` | P90 llegada → fin de toma 9,55 ± 0,26 min; Admisión con ρ punta 0,76. |
| `python run_sweep.py` | P90 11,09 min a 1,1×; límite de servicio interpolado 1,03. |
| `python mejoras.py` | 4 escenarios × 15 cargas × 30 réplicas; caché con huella de código y parámetros. |
| `python analisis_mejoras.py` | Límites 1,03 / 1,22 / 1,22 / 1,57 y diferencias pareadas. |
| `python sens_analisis.py` | Sensibilidad al factor de utilización del analizador. |
| `python sens_supuestos.py` | 12 casos univariados y 9 de robustez; A queda bajo 10 min con Admisión 2,4 y CV Toma 0,80. |
| `python build_economia.py` | Planilla sin errores de fórmula; margen base $22,6 M/mes. |
| Generación local del deck | 17 slides; PDF de 17 páginas; tablas y gráficos sin desbordes. |

La verificación técnica fue ejecutada por el agente de codificación. **No reemplaza la
revisión del grupo**: cada integrante debe poder explicar los comandos, los supuestos y
los números de su bloque.

---

## 8. Declaración de uso de IA

Este trabajo se apoyó en un agente de codificación para implementar el modelo, ejecutar
experimentos, redactar borradores y generar figuras y diapositivas. El grupo definió el
encargo, eligió el caso, aprobó los hitos y aportó los datos de la portada. La revisión
crítica, la verificación de cifras y la defensa oral son responsabilidad del grupo y se
encuentran en curso.

Este registro deja trazabilidad de qué se hizo con apoyo de IA y qué decisiones tomó el
grupo. No atribuye al grupo trabajo no realizado. Si el curso exige una declaración
formal, este apartado puede usarse como base.

---

## 9. Nota de mantenimiento

Si se agrega un prompt, se cambia un resultado o se re-simula, actualizar esta bitácora
y la evidencia correspondiente. La rúbrica valora el detalle del proceso; la bitácora debe
reflejarlo con honestidad, no solo con una lista de frases.
