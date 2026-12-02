import sys

# Derinlik limiti
sys.setrecursionlimit(20000)

# --- YARDIMCI FONKSİYONLAR ---
def to_var(row, col, val):
    return (row * 81) + (col * 9) + val

def to_grid(var):
    var -= 1
    row = var // 81
    col = (var % 81) // 9
    val = (var % 9) + 1
    return row, col, val

# --- SAT ENCODING ---
def encode_sudoku(matrix):
    clauses = []
    # 1. Mevcut Sayılar
    for r in range(9):
        for c in range(9):
            if matrix[r][c] != 0:
                clauses.append([to_var(r, c, matrix[r][c])])

    # 2. Hücre Kuralları
    for r in range(9):
        for c in range(9):
            clauses.append([to_var(r, c, v) for v in range(1, 10)])
            for v1 in range(1, 10):
                for v2 in range(v1 + 1, 10):
                    clauses.append([-to_var(r, c, v1), -to_var(r, c, v2)])

    # 3. Benzersizlik Kuralları (Satır, Sütun, Kutu)
    def add_unique(cells):
        for v in range(1, 10):
            for i in range(len(cells)):
                for j in range(i + 1, len(cells)):
                    r1, c1 = cells[i]
                    r2, c2 = cells[j]
                    clauses.append([-to_var(r1, c1, v), -to_var(r2, c2, v)])

    for r in range(9): add_unique([(r, c) for c in range(9)])
    for c in range(9): add_unique([(r, c) for r in range(9)])
    for r_box in range(0, 9, 3):
        for c_box in range(0, 9, 3):
            add_unique([(r_box + i, c_box + j) for i in range(3) for j in range(3)])
            
    return clauses

# --- DPLL SOLVER (ALGORİTMA) ---
def bcp(clauses, unit):
    modified = []
    for clause in clauses:
        if unit in clause: continue
        if -unit in clause:
            new_clause = [x for x in clause if x != -unit]
            if not new_clause: return -1
            modified.append(new_clause)
        else:
            modified.append(clause)
    return modified

def dpll(clauses, assignment):
    if clauses == -1: return None # Hata kontrolü
    if clauses == []: return assignment

    # Unit Propagation
    for clause in clauses:
        if len(clause) == 1:
            return dpll(bcp(clauses, clause[0]), assignment + [clause[0]])

    # En kısa kuralı seçme
    best_variable = clauses[0][0]
    min_len = float('inf')
    for c in clauses:
        if len(c) < min_len:
            min_len = len(c)
            best_variable = c[0]
            if min_len == 2: break 

    variable = best_variable
    
    # Branching
    sol = dpll(bcp(clauses, variable), assignment + [variable])
    if sol: return sol
    return dpll(bcp(clauses, -variable), assignment + [-variable])

# --- ANA FONKSİYON ---
def solve_sudoku_logic(grid):
    """
    Bu fonksiyon GUI veya API'den 9x9 matris alır,
    Çözülmüş 9x9 matris döndürür. Çözüm yoksa None döndürür.
    """
    clauses = encode_sudoku(grid)
    solution_list = dpll(clauses, [])
    
    if solution_list:
        final_grid = [[0]*9 for _ in range(9)]
        for var in solution_list:
            if var > 0:
                r, c, v = to_grid(var)
                final_grid[r][c] = v
        return final_grid
    else:
        return None