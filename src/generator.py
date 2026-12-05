"""
Generador de puzzles de Sudoku N x N reproducibles (semilla fija).

1) Construye una solucion valida con el patron base y la baraja
   (filas dentro de bandas, columnas dentro de pilas, bandas, pilas, simbolos).
2) Borra un porcentaje de celdas al azar.
"""
import random
from sudoku_csp import box_size


def full_solution(n, rng):
    b = box_size(n)

    def shuffled(groups):
        g = list(range(groups))
        rng.shuffle(g)
        return g

    rows = [g * b + r for g in shuffled(b) for r in shuffled(b)]
    cols = [g * b + c for g in shuffled(b) for c in shuffled(b)]
    symbols = list(range(1, n + 1))
    rng.shuffle(symbols)
    return [symbols[(b * (r % b) + r // b + c) % n] for r in rows for c in cols]


def make_puzzle(n, blank_fraction, seed):
    """Devuelve (puzzle, solucion_conocida)."""
    rng = random.Random(seed)
    sol = full_solution(n, rng)
    puzzle = sol[:]
    cells = list(range(n * n))
    rng.shuffle(cells)
    for pos in cells[: int(n * n * blank_fraction)]:
        puzzle[pos] = 0
    return puzzle, sol
