"""
Experimentos (RT-04, RT-05, RT-06).

Experimento A: tablero 16x16, tamaño de entrada k = numero de celdas vacías
               (k = 40, 70, 100, 115, 130). Para cada k: 1 puzzle fijo (semilla 0),
               5 repeticiones, se reporta el promedio de tiempo.
Experimento B: dificultad extrema (k = 160 en 16x16, 4 semillas) y el puzzle
               9x9 "Arto Inkala". Muestra el limite de ambos algoritmos.
Memoria:       pico de memoria con tracemalloc (corrida aparte, porque
               tracemalloc ralentiza la ejecucion).

Uso:  python src/benchmark.py        (genera results/*.csv, *.png, *.json)
"""
import csv
import json
import math
import os
import statistics
import sys
import time
import tracemalloc

sys.path.insert(0, os.path.dirname(__file__))

from sudoku_csp import (solve_naive, solve_improved, NodeLimitExceeded,
                        parse_puzzle, is_valid_solution)
from generator import make_puzzle

RESULTS = os.path.join(os.path.dirname(__file__), "..", "results")
os.makedirs(RESULTS, exist_ok=True)

N = 16
SIZES = [40, 70, 100, 115, 130]      # celdas vacías (tamaño de entrada)
REPS = 5
CAP = 3_000_000                       # tope de nodos por ejecucion
HARD9 = ("800000000003600000070090200050007000000045700"
         "000100030001000068008500010090000400")


def time_solver(solver, puzzle):
    """Promedio de tiempo en REPS repeticiones. Devuelve (seg_promedio, desv, nodos)."""
    times, nodes = [], None
    for _ in range(REPS):
        t0 = time.perf_counter()
        sol, nodes = solver(puzzle, max_nodes=CAP)
        times.append(time.perf_counter() - t0)
        assert sol is not None and is_valid_solution(sol)
    return statistics.mean(times), statistics.pstdev(times), nodes


def peak_memory(solver, puzzle):
    """Pico de memoria (KiB) de una ejecucion, medido con tracemalloc."""
    tracemalloc.start()
    try:
        solver(puzzle, max_nodes=CAP)
    finally:
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    return peak / 1024


def experiment_a():
    rows = []
    for k in SIZES:
        puzzle, _ = make_puzzle(N, k / (N * N), seed=0)
        assert puzzle.count(0) == k
        row = {"k_vacias": k}
        for name, solver in (("original", solve_naive), ("mejorado", solve_improved)):
            t, sd, nodes = time_solver(solver, puzzle)
            row[f"{name}_tiempo_s"] = t
            row[f"{name}_desv_s"] = sd
            row[f"{name}_nodos"] = nodes
            row[f"{name}_mem_KiB"] = peak_memory(solver, puzzle)
        rows.append(row)
        print(f"k={k:4d} orig={row['original_tiempo_s']:.4f}s ({row['original_nodos']} nodos) "
              f"mejor={row['mejorado_tiempo_s']:.4f}s ({row['mejorado_nodos']} nodos)", flush=True)
    return rows


def experiment_b():
    rows = []
    cases = [("16x16 k=160 semilla %d" % s, make_puzzle(16, 160 / 256, s)[0]) for s in range(4)]
    cases.append(("9x9 Arto Inkala", parse_puzzle(HARD9)))
    for label, puzzle in cases:
        row = {"caso": label}
        for name, solver in (("original", solve_naive), ("mejorado", solve_improved)):
            t0 = time.perf_counter()
            try:
                sol, nodes = solver(puzzle, max_nodes=CAP)
                row[f"{name}_nodos"] = nodes
                row[f"{name}_estado"] = "resuelto"
            except NodeLimitExceeded:
                row[f"{name}_nodos"] = CAP
                row[f"{name}_estado"] = "tope"
            row[f"{name}_tiempo_s"] = time.perf_counter() - t0
        rows.append(row)
        print(row, flush=True)
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def fit_exponential(xs, ys):
    """Ajuste y = A * exp(b*x) por minimos cuadrados sobre ln(y)."""
    lys = [math.log(y) for y in ys]
    mx, my = statistics.mean(xs), statistics.mean(lys)
    b = sum((x - mx) * (ly - my) for x, ly in zip(xs, lys)) / sum((x - mx) ** 2 for x in xs)
    return math.exp(my - b * mx), b


def fit_linear_through_origin(xs, ys):
    """Ajuste y = c*x (curva teorica lineal del mejor caso)."""
    return sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)


def make_plots(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ks = [r["k_vacias"] for r in rows]
    t_o = [r["original_tiempo_s"] for r in rows]
    t_m = [r["mejorado_tiempo_s"] for r in rows]
    n_o = [r["original_nodos"] for r in rows]
    n_m = [r["mejorado_nodos"] for r in rows]

    A, b = fit_exponential(ks, t_o)
    c = fit_linear_through_origin(ks, t_m)
    xs = list(range(ks[0], ks[-1] + 1))

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.semilogy(ks, t_o, "o-", color="#c0392b", lw=2, label="Original (medido)")
    ax.semilogy(ks, t_m, "s-", color="#1f7a4d", lw=2, label="Mejorado MRV+FC (medido)")
    ax.semilogy(xs, [A * math.exp(b * x) for x in xs], "--", color="#c0392b", alpha=.6,
                label=f"Curva teórica original ~ exp({b:.3f}·k)")
    ax.semilogy(xs, [c * x for x in xs], "--", color="#1f7a4d", alpha=.6,
                label="Curva teórica mejorado ~ c·k (mejor caso Ω(k))")
    ax.set_xlabel("Tamaño de entrada: celdas vacías k (tablero 16x16)")
    ax.set_ylabel("Tiempo promedio de 5 corridas (s, escala log)")
    ax.set_title("Tiempo vs. tamaño de entrada")
    ax.grid(True, which="both", alpha=.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "grafica_tiempo.png"), dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.semilogy(ks, n_o, "o-", color="#c0392b", lw=2, label="Original")
    ax.semilogy(ks, n_m, "s-", color="#1f7a4d", lw=2, label="Mejorado MRV+FC")
    ax.semilogy(ks, ks, ":", color="gray", label="Cota inferior: k nodos (sin retrocesos)")
    ax.set_xlabel("Celdas vacías k (tablero 16x16)")
    ax.set_ylabel("Nodos explorados (escala log)")
    ax.set_title("Nodos explorados vs. tamaño de entrada")
    ax.grid(True, which="both", alpha=.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "grafica_nodos.png"), dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    w = 0.35
    idx = range(len(ks))
    ax.bar([i - w / 2 for i in idx], [r["original_mem_KiB"] for r in rows], w,
           color="#c0392b", label="Original")
    ax.bar([i + w / 2 for i in idx], [r["mejorado_mem_KiB"] for r in rows], w,
           color="#1f7a4d", label="Mejorado MRV+FC")
    ax.set_xticks(list(idx))
    ax.set_xticklabels(ks)
    ax.set_xlabel("Celdas vacías k (tablero 16x16)")
    ax.set_ylabel("Pico de memoria (KiB)")
    ax.set_title("Uso de memoria")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "grafica_memoria.png"), dpi=200)
    plt.close(fig)
    return {"exp_original_A": A, "exp_original_b": b, "lineal_mejorado_c": c}


if __name__ == "__main__":
    print("== Experimento A ==")
    a = experiment_a()
    write_csv(os.path.join(RESULTS, "experimento_A.csv"), a)
    print("== Experimento B ==")
    bb = experiment_b()
    write_csv(os.path.join(RESULTS, "experimento_B.csv"), bb)
    fits = make_plots(a)
    with open(os.path.join(RESULTS, "resumen.json"), "w") as f:
        json.dump({"A": a, "B": bb, "ajustes": fits}, f, indent=2)
    print("Ajustes:", fits)
    print("Listo: revisa la carpeta results/")
