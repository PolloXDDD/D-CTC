# ¿Puede una señal regresar a su propio pasado?

[English](README.md) · [Informe de 20 páginas en español](output/pdf/informe-dctc.pdf) · [Trabajos de IBM](results/all-jobs.csv) · [Cómo reproducir los resultados](REPRODUCING.md)

**Resultado al 13 de diciembre de 2026. No se construyó ni se demostró una curva temporal cerrada de Deutsch.** Ejecutamos 23 trabajos en tres procesadores cuánticos, sometimos a prueba dos sistemas clásicos y volvimos a analizar mediciones de otros laboratorios. Las pruebas identificaron varios efectos físicos ordinarios y límites de los instrumentos. Ninguna mostró un trayecto que llevara un sistema a un evento anterior de su propia historia.

Una D-CTC física tendría que satisfacer la condición de autoconsistencia sin que un programa calcule o prepare su solución. También hace falta identificar qué viaja, por qué trayecto y cómo distinguir el retorno de una copia o una realimentación posterior. Una igualdad entre distribuciones puede darse incluso en un circuito corriente.

## La prueba más directa en los procesadores

Invertimos los tres bits de salida de una red de seis qubits. Si la distribución de salida volviera intacta a la entrada y ambos registros fueran fieles, las dos lecturas deberían reflejar el cambio. El efecto final fue de **+88,23 y +87,51 puntos porcentuales** en dos procesadores. El cambio anterior fue de **−0,41 y −0,35 puntos**. Ambos intervalos anteriores del 99 % incluyen cero.

![Contraste de la inversión. Los intervalos de las lecturas anteriores incluyen cero y los de las finales rondan los 88 puntos porcentuales. Las escalas son distintas.](reports/inversion-es.png)

El [protocolo P18](series2/protocols/18-inversion.md) cruzó esta intervención con otra que invirtió temporalmente los bits almacenados. Al aumentar la espera, esta segunda intervención sí afectó a la lectura anterior. La escala concuerda con la pérdida de excitaciones. [Resultados, límites y explicaciones posibles](series2/reports/18-inversion.md).

## Pruebas sin ordenador cuántico

- **Memoria clásica.** En [P12](series2/reports/12-memory.md) se publicaron las lecturas de 8 192 posiciones antes de recibir 32 señales firmadas. Las lecturas previas coincidieron con el valor futuro en el 49,61 % de las posiciones elegidas y el 50,85 % de las de control. El contraste dio p = 0,188. Se verificaron las 4 096 escrituras. El proceso conservó las direcciones virtuales, sin garantía de conservar las mismas celdas físicas.
- **Canales de mensajes.** En [P22](series2/reports/22-packets.md), las decisiones de NIST y drand llegaron después de publicar 2 048 palabras. Interrumpimos una de las dos rutas de respuesta. Coincidieron el 25,90 % en el canal original y el 24,71 % en el alternativo, frente al 25 % esperado por azar. El valor p unilateral fue 0,273. Hubo continuidad de los canales del sistema operativo. La prueba no certifica continuidad de materia o de estado cuántico.
- **Reflexión temporal.** En [P19](series2/reports/19-mirror.md) se revisaron cuatro registros de osciloscopio de Moussa y colaboradores. Los dos máximos de una señal volvieron en orden inverso. El primer máximo del eco llegó 31,2 ns después del segundo máximo de entrada. Dos caídas aparentemente anticipadas en otros registros se repetían al ritmo de los interruptores. Se conservaron los resultados originales y los de nueve controles de fondo.

## Datos de IBM Quantum

| Equipo | Trabajos completados | Mediciones | Segundos de QPU |
|---|---:|---:|---:|
| ibm_kingston | 10 | 441 088 | 151 |
| ibm_fez | 9 | 315 136 | 107 |
| ibm_marrakesh | 4 | 189 696 | 65 |
| **Total** | **23** | **945 920** | **323** |

Los totales incluyen todas las lecturas devueltas por IBM. Los 11 216 circuitos contabilizados incluyen repeticiones. Una segunda descarga confirmó los programas y los archivos de bits. Se utilizó la misma cuenta, así que esta verificación comprueba la integridad de los archivos. Una réplica independiente requiere otro equipo de investigación. El [primer envío de P20](series2/data/p20-kingston/failure.json) superó el límite de circuitos por ciclo y no produjo datos. Se conserva aparte. No se usaron simuladores ni se descartaron ensayos por su resultado.

## Guía de lectura

| Pregunta | Hallazgo y archivos |
|---|---|
| ¿Qué exige la condición de Deutsch? | [Ecuación, hipótesis y contraejemplos](theory/boundaries.md). Una serie de interacciones ordinarias puede producir exactamente el mismo estado que un modelo de retorno parcial. |
| ¿Una elección posterior cambia un registro previo? | [P06](reports/06-temporal.md) publicó los bits 105 s antes del reto, con dos trabajos distintos. [P08](reports/08-late-coin.md) mantuvo un solo circuito sin acceso externo al primer resultado durante su ejecución. |
| ¿El entrelazamiento o la teleportación abren una ruta? | [P05](reports/05-parity.md) y [P07](reports/07-teleport.md) muestran el papel de las copias, la información de Bell y las correcciones. |
| ¿Se reprodujo la señal de intercambio débil? | [P09](reports/09-exchange.md) seleccionó un ángulo llamativo. [P11](reports/11-repeat.md) lo repitió en dos dispositivos sin reproducir el efecto. [Síntesis de P01 a P11](reports/synthesis.md). |
| ¿Coinciden las sondas de entrada y salida? | [P13](series2/reports/13-split.md) midió un desacuerdo en dos equipos. [P17](series2/reports/17-cycle.md) comprobó una regla de tres estaciones y motivó [P18](series2/reports/18-inversion.md). |
| ¿Importa cómo se prepara el mismo estado promedio? | [P20](series2/reports/20-ensemble.md) no resolvió una diferencia entre las dos preparaciones. [P21](series2/reports/21-reference.md) reprodujo una anomalía que seguía sobre todo al valor final del detector. |
| ¿Una sola copia produce una respuesta no lineal? | [P23](series2/reports/23-harmonic.md) midió un tercer armónico de −0,0164. El intervalo del 99 % fue de −0,0664 a +0,0336, frente a la predicción de −0,25. |
| ¿Qué muestran otros laboratorios? | [Espines](series2/reports/14-spins.md), [láser de anillo](series2/reports/15-rotation.md) e [interruptor cuántico](series2/reports/16-switch.md). Los archivos indican procedencia y límites. Ninguna de estas mediciones se sumó al recuento de IBM. |

## Qué haría falta para demostrarlo

Una prueba más fuerte combinaría un registro temprano independiente, una elección externa posterior, continuidad comprobable del portador y la posibilidad de interrumpir la ruta propuesta. El servicio utilizado acepta programas completos y devuelve los datos por lotes. Los ensayos no identificaron un enlace físico hacia el pasado. Esta limitación no constituye una prohibición general de otras teorías.

- [Cómo probar una ruta candidata](theory/next-experiment.md)
- [Espejos temporales, luz rápida y atajos geométricos](theory/practical-links.md)
- [Fuentes y antecedentes](theory/sources.md)
- [Guía del archivo de IBM](results/README.md) y [segunda serie](series2/data/README.md)
