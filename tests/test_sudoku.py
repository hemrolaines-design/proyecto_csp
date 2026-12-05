"""Pruebas de correctitud (RT-03). Ejecutar: python -m unittest discover -s tests -v"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from sudoku_csp import (solve_naive, solve_improved, is_valid_solution,
                        parse_puzzle, NodeLimitExceeded)
from generator import make_puzzle

SOLVERS = [("naive", solve_naive), ("improved", solve_improved)]

EASY = ("530070000600195000098000060800060003400803001"
        "700020006060000280000419005000080079")
EASY_SOL = ("534678912672195348198342567859761423426853791"
            "713924856961537284287419635345286179")
# Puzzle con una sola pista faltante (caso limite: 1 celda vacia)
ONE_EMPTY = EASY_SOL[:-1] + "."
# Puzzle dificil conocido (Arto Inkala, 2012)
HARD = ("800000000003600000070090200050007000000045700"
        "000100030001000068008500010090000400")
# Contradiccion: dos 5 en la primera fila
INVALID = "55" + "." * 79
# Sin solucion: las pistas no chocan entre si, pero la celda (0,8) no admite ningun valor
# (la fila 0 ya tiene 1..8 y la columna 8 tiene un 9)
NO_SOLUTION = "12345678." + "." * 8 + "9" + "." * 63


class TestSudoku(unittest.TestCase):
    def test_easy_matches_known_solution(self):
        for name, solver in SOLVERS:
            with self.subTest(solver=name):
                sol, _ = solver(parse_puzzle(EASY))
                self.assertEqual("".join(map(str, sol)), EASY_SOL)

    def test_one_empty_cell(self):
        for name, solver in SOLVERS:
            with self.subTest(solver=name):
                sol, _ = solver(parse_puzzle(ONE_EMPTY))
                self.assertEqual("".join(map(str, sol)), EASY_SOL)

    def test_already_solved(self):
        for name, solver in SOLVERS:
            with self.subTest(solver=name):
                sol, _ = solver(parse_puzzle(EASY_SOL))
                self.assertEqual("".join(map(str, sol)), EASY_SOL)

    def test_invalid_initial_clues(self):
        for name, solver in SOLVERS:
            with self.subTest(solver=name):
                sol, _ = solver(parse_puzzle(INVALID))
                self.assertIsNone(sol)

    def test_unsolvable(self):
        for name, solver in SOLVERS:
            with self.subTest(solver=name):
                sol, _ = solver(parse_puzzle(NO_SOLUTION))
                self.assertIsNone(sol)

    def test_hard_puzzle_improved_valid(self):
        sol, _ = solve_improved(parse_puzzle(HARD))
        self.assertTrue(is_valid_solution(sol))

    def test_both_solvers_agree_on_generated(self):
        for n in (4, 9):
            for seed in range(5):
                puzzle, _ = make_puzzle(n, 0.5, seed)
                a, _ = solve_naive(puzzle)
                b, _ = solve_improved(puzzle)
                self.assertTrue(is_valid_solution(a))
                self.assertTrue(is_valid_solution(b))
                # ambas respetan las pistas originales
                for sol in (a, b):
                    for i, v in enumerate(puzzle):
                        if v:
                            self.assertEqual(sol[i], v)

    def test_16x16(self):
        puzzle, _ = make_puzzle(16, 0.5, 1)
        sol, _ = solve_improved(puzzle)
        self.assertTrue(is_valid_solution(sol))

    def test_node_limit(self):
        with self.assertRaises(NodeLimitExceeded):
            solve_naive(parse_puzzle(HARD), max_nodes=10)

    def test_improved_uses_fewer_nodes_on_hard(self):
        _, n_improved = solve_improved(parse_puzzle(HARD))
        _, n_naive = solve_naive(parse_puzzle(HARD), max_nodes=20_000_000)
        self.assertLess(n_improved, n_naive)


if __name__ == "__main__":
    unittest.main()
