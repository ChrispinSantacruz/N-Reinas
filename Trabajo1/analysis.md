Análisis: Algoritmo Evolutivo para las N-Reinas

**Parte 1 — Conceptos clave**

1. ¿Qué es el problema de las N-Reinas?
- Definición: Colocar N reinas en un tablero N×N de forma que ninguna reina pueda atacar a otra. Las reinas atacan en filas, columnas y diagonales.
- Formulación: Encontrar una asignación de posiciones (una por columna, por ejemplo) tal que no existan pares en la misma fila ni en la misma diagonal.
- Restricción principal: No deben existir pares de reinas compartiendo fila o diagonal. En una representación por permutación (vector de tamaño N) la restricción de columna se satisface por diseño (una reina por columna), por lo que solo hay que evitar conflictos en filas y diagonales.

2. ¿Qué características tiene un algoritmo evolutivo? Componentes básicos:
- Población: Conjunto de posibles soluciones (individuos) que evolucionan.
- Selección: Mecanismo para escoger padres para reproducción basándose en su aptitud.
- Cruzamiento (crossover): Operador que combina información de dos padres para crear hijos.
- Mutación: Operador que introduce variación aleatoria en un individuo para explorar el espacio de búsqueda.
- Evaluación (fitness): Función que cuantifica la calidad de una solución; guía la selección.

3. Importancia de la función de aptitud y definición para N-Reinas:
- Importancia: La función de aptitud orienta la búsqueda; si no refleja bien la calidad, la selección no conducirá hacia soluciones válidas.
- Para N-Reinas (minimización): se puede definir como el número de pares de reinas en conflicto (filas o diagonales). Un fitness de 0 significa solución válida.

4. Métodos de selección — torneo y ruleta:
- Selección por torneo: Se eligen k individuos al azar y el mejor (menor fitness aquí) gana y es seleccionado. Es simple, eficiente y permite regular la presión de selección mediante k.
- Selección proporcional (ruleta): Cada individuo tiene probabilidad proporcional a su aptitud relativa. Para minimización se suele convertir a maximización (por ejemplo, usar 1/(1+conflictos)) o normalizar. La ruleta promueve la diversidad pero es sensible a diferencias grandes en aptitud.

5. Métodos de mutación para N-Reinas y elección:
- Mutación por intercambio (swap): Intercambiar las filas de dos columnas (válido para representación por permutación). Mantiene la propiedad de permutación.
- Mutación de inversión (reverse segment): Invertir un segmento del vector.
- Reubicación aleatoria: Mover la reina de una columna a otra fila (rompe la permutación si no se acompaña de reparación).
- Elección más adecuada: Mutación por intercambio, porque preserva la estructura de permutación (una reina por fila/columna) y es simple; además, introduce cambios controlados para explorar.

6. Impacto del tamaño de la población en generaciones necesarias:
- Intuitivamente, poblaciones más grandes ofrecen mayor diversidad y mayor probabilidad de contener buenos constructores (soluciones parciales), lo que suele reducir el número de generaciones necesarias para converger.
- Sin embargo, poblaciones más grandes incrementan el coste por generación (más evaluaciones). Existe un trade-off entre coste por generación y número de generaciones.


**Parte 2 — Implementación (resumen del código)**

- Archivo: `nqueens_ea.py` (implementado en Python).
- Representación: Permutación de 0..N-1; índice = columna, valor = fila.
- Fitness: Número de pares de reinas en conflicto (filas y diagonales), a minimizar.
- Selección: Torneo con parámetro `k` (se usa k=3 en los experimentos).
- Cruzamiento: Order Crossover (OX) adaptado a permutaciones.
- Mutación: Swap mutation con probabilidad `mutation_rate` (intercambia dos posiciones).
- Estrategia: Generacional (se reemplaza toda la población cada generación). No se incluyó elitismo explícito en esta versión.

### Detalle de operadores evolutivos implementados

- Padres y selección:
  - Selección por torneo (k=3). Para elegir un padre se seleccionan k individuos al azar de la población y se escoge el de mejor fitness (menor número de conflictos). Esto introduce presión de selección controlable por k.

- Cruce (Order Crossover, OX):
  - Dado dos padres (permutaciones) se elige aleatoriamente un segmento [a,b] y se copia ese bloque del padre A al hijo en la misma posición. A continuación se rellenan las posiciones vacías con los genes del padre B en el orden en que aparecen, omitiendo los ya copiados. Se generan dos hijos aplicando OX en ambos sentidos (A×B y B×A).

- Hijos:
  - Tras el cruce se generan dos hijos que reciben la mutación (posible intercambio) individualmente. Los hijos reemplazan a la siguiente generación en el esquema generacional.

- Mutación (Swap):
  - Con probabilidad `mutation_rate` se seleccionan dos posiciones y se intercambian. Mantiene la naturaleza de permutación y aporta exploración local.

- Fitness:
  - Cuenta los pares de reinas que se atacan por fila o por diagonal. Es una función entera ≥0; 0 indica solución válida. En la selección se minimiza esta función.

Por ejemplo, flujo de creación de individuos por una reproducción:
- Selección: torneo elige `parent1` y `parent2`.
- Cruce: aplicar OX → `child1`, `child2`.
- Mutación: aplicar swap a cada hijo con probabilidad `mutation_rate`.
- Inserción: los hijos entran en la nueva población (hasta completar el tamaño objetivo).

Estas decisiones están justificadas por la idoneidad de OX y swap para problemas de permutación (p. ej. TSP o N-Reinas) donde mantener la estructura de permutación es crucial.

### Interfaz visual

Se implementó una GUI simple con `tkinter` que muestra el mejor individuo encontrado hasta la generación actual. Características:
- Lanza con: `python nqueens_ea.py --visual`.
- Muestra el tablero (cada casilla y reinas como óvalos rojos) y el valor de `fitness` del mejor individuo.
- Actualiza cada ~200 ms para ver la evolución intergeneracional.

La GUI es útil para documentación y demostraciones en vivo para observar cómo progresan los mejores individuos y cómo variantes de parámetros (por ejemplo, mutación) cambian la dinámica.



**Parte 3 — Análisis de experimentos (resultados obtenidos)**

Resumen de la rejilla ejecutada (valores clave extraídos de la salida experimental):
- Ns probados: 6 y 8.
- Tamaños de población: 20, 50, 100.
- Tasas de mutación probadas: 0.05, 0.1, 0.2.
- Repeticiones: 5 por configuración.

1) ¿Cuántas generaciones fueron necesarias para encontrar una solución válida para N=6 y N=8? ¿Cómo varía con el tamaño de la población?
- N = 6 (resumen por configuración - números son promedios impresos en la ejecución):
  - pop=20: mu=0.05 -> avg_gens=814.40 (encontró 3/5), mu=0.1 -> avg_gens=418.60 (4/5), mu=0.2 -> avg_gens=317.20 (5/5).
  - pop=50: mu=0.05 -> avg_gens=1.00 (5/5), mu=0.1 -> avg_gens=520.80 (4/5, alto por una corrida que no encontró), mu=0.2 -> avg_gens=1.40 (5/5).
  - pop=100: mu=0.05 -> avg_gens=1.20 (5/5), mu=0.1 -> avg_gens=2.00 (5/5), mu=0.2 -> avg_gens=1.60 (5/5).
  Observación: Para N=6, en general aumentar la población (50, 100) redujo drásticamente el número de generaciones necesarias en la mayoría de las combinaciones. Configuraciones con pop pequeño (20) mostraron gran variabilidad y ocasionalmente no convergieron en el máximo de generaciones.

- N = 8 (resumen):
  - pop=20: mu=0.05 -> avg_gens=179.60, mu=0.1 -> avg_gens=5.80, mu=0.2 -> avg_gens=43.40 (todas 5/5).
  - pop=50: mu=0.05 -> avg_gens=1.20, mu=0.1 -> avg_gens=2.20, mu=0.2 -> avg_gens=2.60 (5/5).
  - pop=100: mu=0.05 -> avg_gens=3.40, mu=0.1 -> avg_gens=2.80, mu=0.2 -> avg_gens=1.80 (5/5).
  Observación: Para N=8 también se ve que poblaciones mayores (50,100) tienden a necesitar menos generaciones y presentan menor varianza. Para pop=20 la tasa de mutación tuvo un efecto fuerte (mu=0.1 fue muy efectiva en estos runs).

Conclusión sobre tamaño de población: En estos experimentos la población mayor (50 y 100) generalmente redujo el número de generaciones necesarias y estabilizó la convergencia. Poblaciones muy pequeñas aumentan la varianza y el riesgo de estancamiento.

2) ¿Cómo influye la tasa de mutación en la convergencia? (valores probados: 0.05, 0.1, 0.2)
- Patrón observado: No existe una única tasa óptima universal; depende de N y del tamaño de la población. En varios casos:
  - Con pop pequeña (20) para N=6, una tasa más alta (0.2) mejoró la probabilidad de encontrar solución y redujo el promedio de generaciones (probablemente por mayor exploración ayudando a escapar de óptimos locales).
  - Para N=8 y pop=20, mu=0.1 fue la más efectiva en estos runs (mucho menor avg_gens que 0.05 o 0.2).
  - Para poblaciones grandes, la diferencia entre tasas se reduce y todas con frecuencia convergieron rápido.
- Interpretación: Una tasa baja favorece explotación (mejora soluciones existentes) pero puede producir estancamiento; una tasa alta favorece exploración pero puede destruir buenos bloques de solución. Una tasa intermedia (0.1) suele ser una buena elección por balance.

3) Diferencia entre búsqueda aleatoria y enfoque evolutivo (basado en resultados):
- Búsqueda aleatoria: Generar soluciones al azar (permutaciones) hasta encontrar una con fitness 0. Probabilidad de éxito por intento para N=8 es ~92/8! ≈ 0.00228 (ya que hay 92 soluciones distintas para N=8 sobre 40320 permutaciones). La esperanza de intentos hasta éxito ≈ 1/0.00228 ≈ 438 intentos.
- Enfoque evolutivo: En muchos casos aquí el EA encontró soluciones en ~1–5 generaciones con poblaciones de 50 (cada generación evalúa 50 individuos → 50–250 evaluaciones), que es menor en promedio que la búsqueda aleatoria esperada. El EA aprovecha selección y cruce para recombinar buenos fragmentos y guiar la búsqueda.
- Conclusión: El EA es claramente más eficiente que muestreos puramente aleatorios en estos experimentos, porque reutiliza información entre generaciones y explora el espacio de forma dirigida.

4) Mejoras de eficiencia sin aumentar el número de generaciones:
- Introducir elitismo (preservar los mejores individuos entre generaciones) para no perder avances.
- Hibridar con búsqueda local (algoritmo memético): aplicar una búsqueda local (por ejemplo hill-climbing de intercambios) sobre cada hijo para mejorar rápidamente la aptitud.
- Usar operadores de cruce diseñados para el problema (p. ej. PMX) o reparación/heurísticas que eviten crear hijos de baja calidad.
- Inicialización heurística: empezar parte de la población con soluciones construidas por heurísticas (p. ej. colocar reinas usando heurística greedy) para acelerar la convergencia.
- Cálculo incremental de fitness y caching para reducir coste por evaluación.


**Archivos generados**
- `nqueens_ea.py` — código del EA y experimento.
- `results.csv` — salida detallada (si fue generada en el directorio).
- `analysis.md` — este documento con teoría y análisis.


**Cómo convertir `analysis.md` a PDF**
Opciones:
- Usar VS Code: abrir `analysis.md` y usar la extensión "Markdown PDF" o "Markdown Preview Enhanced" y exportar a PDF.
- Usar `pandoc` (si está instalado):

```powershell
pandoc analysis.md -o analysis.pdf
```

- Abrir en un editor (Word/LibreOffice) y exportar a PDF.


Si quieres, puedo:
- Generar el PDF automáticamente (si tienes `pandoc` instalado puedo llamarlo aquí).
- Añadir gráficas (boxplots) que comparen generaciones por configuración.
- Añadir elitismo o búsqueda local al código y volver a ejecutar pruebas.



Fecha y notas: resultados reproducibles dependen de la semilla y del número de repeticiones; se recomienda repetir más veces y calcular medianas y desviaciones estándar para un análisis estadístico más robusto.
