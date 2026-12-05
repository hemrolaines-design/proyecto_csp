"""
Sudoku como Problema de Satisfaccion de Restricciones (CSP).

Contiene dos solvers para tableros N x N (N = b*b: 4, 9, 16, 25, ...):

  1. solve_naive    -> Backtracking original: recorre las celdas en orden fijo,
                       prueba los valores 1..N y comprueba restricciones
                       escaneando fila, columna y caja.
  2. solve_improved -> Backtracking mejorado: heuristica MRV (Minimum Remaining
                       Values) + poda por Forward Checking, con dominios
                       representados como mascaras de bits.

Ambos devuelven (solucion, nodos) donde "nodos" es el numero de asignaciones
intentadas (medida de trabajo independiente del hardware).

Un tablero se representa como lista plana de N*N enteros; 0 = celda vacia.
"""
import math
import sys
from functools import lru_cache

sys.setrecursionlimit(20000)


class NodeLimitExceeded(Exception):
    """Se lanza cuando el solver supera el maximo de nodos permitido."""


def box_size(n):
    """Devuelve b tal que b*b == n; error si n no es cuadrado perfecto."""
    b = math.isqrt(n)
    if b * b != n:
        raise ValueError(f"N={n} no es un cuadrado perfecto")
    return b


# ----------------------------------------------------------------------
# 1. BACKTRACKING ORIGINAL
# ----------------------------------------------------------------------
def _is_valid(board, n, b, pos, val):
    """Comprueba que 'val' no choque en fila, columna ni caja. Costo O(N)."""
    r, c = divmod(pos, n)
    for k in range(n):
        if board[r * n + k] == val:          # fila
            return False
        if board[k * n + c] == val:          # columna
            return False
    br, bc = (r // b) * b, (c // b) * b
    for i in range(b):                        # caja
        for j in range(b):
            if board[(br + i) * n + bc + j] == val:
                return False
    return True


def solve_naive(puzzle, max_nodes=None):
    """Backtracking clasico. Devuelve (solucion | None, nodos)."""
    n = box_size_of_board(puzzle)
    b = box_size(n)
    board = list(puzzle)
    empties = [i for i, v in enumerate(board) if v == 0]
    nodes = 0

    def rec(k):
        nonlocal nodes
        if k == len(empties):
            return True
        pos = empties[k]
        for val in range(1, n + 1):
            if _is_valid(board, n, b, pos, val):
                nodes += 1
                if max_nodes is not None and nodes > max_nodes:
                    raise NodeLimitExceeded
                board[pos] = val
                if rec(k + 1):
                    return True
                board[pos] = 0               # backtrack
        return False

    if not _initial_consistent(board, n, b):
        return None, 0
    ok = rec(0)
    return (board if ok else None), nodes


# ----------------------------------------------------------------------
# 2. BACKTRACKING MEJORADO: MRV + FORWARD CHECKING
# ----------------------------------------------------------------------
@lru_cache(maxsize=None)
def _build_peers(n, b):
    """Para cada celda, lista de celdas que comparten fila, columna o caja."""
    peers = []
    for pos in range(n * n):
        r, c = divmod(pos, n)
        s = set()
        for k in range(n):
            s.add(r * n + k)
            s.add(k * n + c)
        br, bc = (r // b) * b, (c // b) * b
        for i in range(b):
            for j in range(b):
                s.add((br + i) * n + bc + j)
        s.discard(pos)
        peers.append(tuple(s))
    return tuple(peers)


def solve_improved(puzzle, max_nodes=None):
    """Backtracking con MRV + Forward Checking. Devuelve (solucion | None, nodos)."""
    n = box_size_of_board(puzzle)
    b = box_size(n)
    peers = _build_peers(n, b)
    full = (1 << n) - 1                       # bit (v-1) encendido => v posible
    domains = [full] * (n * n)
    assigned = [0] * (n * n)
    nodes = 0

    def assign(doms, pos, val):
        """Asigna val a pos y poda a los vecinos. False si algun dominio queda vacio."""
        bit = 1 << (val - 1)
        doms[pos] = bit
        for p in peers[pos]:
            if doms[p] & bit:
                doms[p] &= ~bit
                if doms[p] == 0:
                    return False
        return True

    # Pistas iniciales
    for pos, v in enumerate(puzzle):
        if v:
            if not (domains[pos] >> (v - 1)) & 1:
                return None, 0
            if not assign(domains, pos, v):
                return None, 0
            assigned[pos] = v

    def rec(doms, asg, remaining):
        nonlocal nodes
        if remaining == 0:
            return asg
        # MRV: celda libre con menos valores posibles (O(N^2))
        best, best_cnt = -1, n + 1
        for p in range(n * n):
            if asg[p] == 0:
                cnt = doms[p].bit_count()
                if cnt < best_cnt:
                    best, best_cnt = p, cnt
                    if cnt == 1:
                        break
        d = doms[best]
        while d:
            low = d & -d                      # bit menos significativo
            val = low.bit_length()
            d ^= low
            nodes += 1
            if max_nodes is not None and nodes > max_nodes:
                raise NodeLimitExceeded
            new_doms = doms[:]               # copia: permite deshacer
            if assign(new_doms, best, val):
                new_asg = asg[:]
                new_asg[best] = val
                res = rec(new_doms, new_asg, remaining - 1)
                if res is not None:
                    return res
        return None

    remaining = sum(1 for v in assigned if v == 0)
    res = rec(domains, assigned, remaining)
    return res, nodes


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def box_size_of_board(board):
    """Deduce N a partir del largo de la lista (N*N celdas)."""
    n = math.isqrt(len(board))
    if n * n != len(board):
        raise ValueError("El tablero debe tener N*N celdas")
    return n


def _initial_consistent(board, n, b):
    """Verifica que las pistas dadas no se contradigan entre si."""
    for pos, v in enumerate(board):
        if v:
            board[pos] = 0
            ok = _is_valid(board, n, b, pos, v)
            board[pos] = v
            if not ok:
                return False
    return True


def is_valid_solution(board):
    """True si 'board' es un Sudoku completo y correcto."""
    n = box_size_of_board(board)
    b = box_size(n)
    target = set(range(1, n + 1))
    for i in range(n):
        if {board[i * n + j] for j in range(n)} != target:
            return False
        if {board[j * n + i] for j in range(n)} != target:
            return False
    for br in range(0, n, b):
        for bc in range(0, n, b):
            if {board[(br + i) * n + bc + j] for i in range(b) for j in range(b)} != target:
                return False
    return True


def parse_puzzle(text):
    """Convierte una cadena de 81 caracteres ('.' o '0' = vacio) a lista de enteros."""
    return [0 if ch in ".0" else int(ch) for ch in text.strip()]


def format_board(board):
    """Texto legible de un tablero 9x9 (o NxN con valores < 10)."""
    n = box_size_of_board(board)
    b = box_size(n)
    lines = []
    for r in range(n):
        if r and r % b == 0:
            lines.append("-" * (n * 2 + b - 1))
        row = []
        for c in range(n):
            if c and c % b == 0:
                row.append("|")
            row.append(str(board[r * n + c]) if board[r * n + c] else ".")
        lines.append(" ".join(row))
    return "\n".join(lines)
