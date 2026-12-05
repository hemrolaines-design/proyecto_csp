# Backtracking con poda y heurísticas — Sudoku como CSP

**Asignatura:** Análisis de Algoritmos · Ingeniería en Sistemas Computacionales
**Estudiante:** Henri Fabricio Laínez Rosales · **Código:** 0119010021
**Docente:** Ing. Obed Zamir Martínez
**Proyecto #13:** Backtracking con poda y heurísticas (Sudoku / horarios como CSP) — tecnología: planificación automática y solvers de restricciones

Este repositorio compara dos algoritmos que resuelven Sudoku de tamaño N×N, tratado como un problema de satisfacción de restricciones (CSP):

| Versión | Archivo / función | Idea |
|---|---|---|
| Original | `src/sudoku_csp.py` → `solve_naive` | Backtracking clásico: celdas en orden fijo, valores 1…N, comprobación escaneando fila, columna y caja. |
| Mejorada | `src/sudoku_csp.py` → `solve_improved` | MRV (elegir la celda con menos candidatos) + forward checking (podar los dominios de los vecinos) con máscaras de bits. |

Ambas se implementaron desde cero, sin librerías de CSP. La única dependencia externa es `matplotlib`, y solo para las gráficas.

---

## Paso a paso

### Paso 1. Requisitos

- Python 3.10 o superior (se probó con 3.13). Para comprobarlo: `python --version`.
- `git`, para clonar y subir el repositorio.

### Paso 2. Obtener el código

```bash
git clone <URL-de-tu-repositorio>
cd proyecto_csp
```

### Paso 3. Instalar la única dependencia (solo para las gráficas)

```bash
pip install -r requirements.txt
```

Las pruebas y el demo funcionan sin instalar nada.

### Paso 4. Correr las pruebas de correctitud

```bash
python -m unittest discover -s tests -v
```

Resultado esperado: `Ran 10 tests ... OK`. Las pruebas cubren estos casos:

- Un puzzle fácil, comparado con su solución conocida.
- Un tablero con una sola celda vacía.
- Un tablero ya resuelto.
- Pistas que se contradicen.
- Un tablero sin solución.
- Un puzzle difícil (Arto Inkala).
- Acuerdo entre ambos algoritmos en tableros generados de 4×4 y 9×9.
- Un tablero de 16×16.
- El tope de nodos.

### Paso 5. Ver el demo

```bash
python src/demo.py             # puzzle fácil
python src/demo.py --dificil   # puzzle de Arto Inkala
```

Muestra el tablero de entrada, los **nodos** explorados por cada algoritmo, el tiempo y la solución. Un nodo es una asignación intentada de un valor a una celda.

### Paso 6. Ejecutar los experimentos

```bash
python src/benchmark.py
```

Tarda unos **2 a 3 minutos**. Genera la carpeta `results/` con estos archivos:

| Archivo | Contenido |
|---|---|
| `experimento_A.csv` | Tablero 16×16, k = 40, 70, 100, 115 y 130 celdas vacías. Por cada tamaño: promedio de 5 repeticiones, desviación, nodos y pico de memoria, de ambas versiones. |
| `experimento_B.csv` | Casos extremos: 16×16 con k = 160 (4 puzzles) y el 9×9 de Arto Inkala. |
| `grafica_tiempo.png` | Tiempo frente al tamaño de entrada, en escala logarítmica, con las curvas teóricas ajustadas. |
| `grafica_nodos.png` | Nodos explorados frente al tamaño de entrada. |
| `grafica_memoria.png` | Pico de memoria de cada versión. |
| `resumen.json` | Todos los datos y los parámetros de los ajustes. |

Los puzzles se generan con una semilla fija (`src/generator.py`), así que **los nodos salen siempre iguales**. Los **tiempos** cambian un poco de un computador a otro, pero deben conservar la misma forma.

### Paso 7. Interpretar los resultados

Resultados de la corrida usada en la presentación (tablero 16×16, promedio de 5 corridas):

| k vacías | Nodos original | Nodos mejorado | Tiempo original | Tiempo mejorado |
|---:|---:|---:|---:|---:|
| 40 | 40 | 40 | 0,66 ms | 0,87 ms |
| 70 | 79 | 70 | 0,84 ms | 0,83 ms |
| 100 | 227 | 100 | 2,10 ms | 0,99 ms |
| 115 | 2 310 | 115 | 22,1 ms | 1,15 ms |
| 130 | 71 774 | 136 | 638 ms | 1,35 ms |

- Con pocas celdas vacías empatan. A partir de unas 100 vacías, el original crece de forma explosiva y el mejorado casi no cambia.
- Con k = 130, el mejorado explora unas 530 veces menos nodos y es unas 470 veces más rápido.
- Su costo es la memoria: unos 551 KiB frente a unos 9 KiB del original, porque guarda una copia de los dominios por nivel de recursión.
- Con k = 160, el original no termina en 3 millones de nodos en ninguno de los 4 puzzles. El mejorado resuelve 3 de 4. El cuarto también supera el tope, porque la mejora no elimina el peor caso.

### Paso 8. Usar los solvers con tu propio puzzle

```python
import sys
sys.path.insert(0, "src")
from sudoku_csp import solve_improved, parse_puzzle, format_board

texto = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
solucion, nodos = solve_improved(parse_puzzle(texto))   # 0 o . = celda vacía
print(format_board(solucion), nodos)
```

Para otros tamaños (4×4, 16×16, …) pasa una lista plana de N·N enteros, con 0 en las celdas vacías. N debe ser un cuadrado perfecto.

### Paso 9. Subir el proyecto a GitHub con historial propio

El documento pide un repositorio con README e historial de commits propio, así que haz commits pequeños a medida que revisas cada parte. Una secuencia sugerida:

```bash
git init
git add src/sudoku_csp.py src/generator.py
git commit -m "Implementa backtracking original y estructura del CSP"
git add tests/
git commit -m "Agrega pruebas de correctitud con casos límite"
git add src/sudoku_csp.py
git commit -m "Agrega mejora MRV + forward checking con máscaras de bits"
git add src/benchmark.py src/demo.py
git commit -m "Agrega benchmark (5 tamaños x 5 repeticiones) y demo"
git add results/ README.md requirements.txt .gitignore
git commit -m "Agrega resultados, gráficas y README"
git branch -M main
git remote add origin <URL-de-tu-repositorio>
git push -u origin main
```

Cada commit debe corresponder a algo que revisaste y entendiste. Si cambias algo del código, haz un commit nuevo que lo explique.

---

## Estructura

```
proyecto_csp/
├── README.md
├── requirements.txt
├── src/
│   ├── sudoku_csp.py   # los dos solvers y utilidades
│   ├── generator.py    # generador de puzzles con semilla
│   ├── benchmark.py    # experimentos, memoria y gráficas
│   └── demo.py         # demostración
├── tests/
│   └── test_sudoku.py  # 10 pruebas de correctitud
└── results/            # CSV, JSON y gráficas generados
```

## Resumen del análisis

Sea N el lado del tablero y k el número de celdas vacías (el tamaño de entrada).

| | Original | Mejorado |
|---|---|---|
| Recurrencia | T(k) ≤ N·T(k−1) + c·N² | — |
| Tiempo, peor caso | O(N^(k+1)) | O(N^k) nodos; NP-completo |
| Tiempo, mejor caso | Ω(k·N); Θ(k·N) si cada celda acierta con el primer valor | Ω(k) nodos |
| Costo por nodo | O(N²) | O(N²), con constantes mayores |
| Memoria | Θ(N²) | O(k·N²) |

El Teorema Maestro no aplica: el problema no se divide en subproblemas de tamaño n/b, solo baja de k a k−1. La recurrencia se resuelve desarrollándola. El caso promedio no tiene fórmula cerrada y se mide experimentalmente.

## Declaración de uso de inteligencia artificial

> Completa esta sección con la verdad antes de entregar. El documento de la asignación exige declarar qué herramienta se usó y para qué.
>
> Ejemplo: «Se usó Claude (Anthropic) como apoyo para estructurar el código, generar las diapositivas y el guion, y aclarar dudas sobre MRV y forward checking. El estudiante revisó, ejecutó y puede explicar cada línea del código y cada paso del análisis.»

## Referencias

- Cormen, T., Leiserson, C., Rivest, R. y Stein, C. *Introduction to Algorithms* (4.ª ed.). MIT Press.
- Russell, S. y Norvig, P. *Artificial Intelligence: A Modern Approach* (4.ª ed.). Pearson. (Capítulo sobre problemas de satisfacción de restricciones.)
- Yato, T. y Seta, T. (2003). Complexity and completeness of finding another solution and its application to puzzles. *IEICE Transactions on Fundamentals*, E86-A(5), 1052–1060.
