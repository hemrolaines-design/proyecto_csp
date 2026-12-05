"""
Demostracion para el video: resuelve un Sudoku 9x9 con ambos algoritmos
y muestra el tablero, los nodos explorados y el tiempo.

Uso:  python src/demo.py            (puzzle facil)
      python src/demo.py --dificil  (puzzle de Arto Inkala)
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

from sudoku_csp import (solve_naive, solve_improved, parse_puzzle,
                        format_board, is_valid_solution)

FACIL = ("530070000600195000098000060800060003400803001"
         "700020006060000280000419005000080079")
DIFICIL = ("800000000003600000070090200050007000000045700"
           "000100030001000068008500010090000400")


def main():
    texto = DIFICIL if "--dificil" in sys.argv else FACIL
    puzzle = parse_puzzle(texto)
    print("Puzzle de entrada:")
    print(format_board(puzzle))
    print(f"\nCeldas vacias (k) = {puzzle.count(0)}\n")

    for nombre, solver in (("Original (backtracking)", solve_naive),
                           ("Mejorado (MRV + forward checking)", solve_improved)):
        t0 = time.perf_counter()
        sol, nodos = solver(puzzle)
        ms = (time.perf_counter() - t0) * 1000
        print(f"{nombre}: {nodos} nodos, {ms:.2f} ms, "
              f"solucion valida = {is_valid_solution(sol)}")

    print("\nSolucion:")
    print(format_board(sol))


if __name__ == "__main__":
    main()
