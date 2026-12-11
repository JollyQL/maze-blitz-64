"""64-Maze Blitz: fastest exact solver, bit-parallel breadth-first search.

Reads the batch in /input/<id>.in (T mazes, each "R C" then R rows of
'.', '#', 'S', 'E') and writes one line per maze to /output/<id>.out:
the fewest 4-directional steps from S to E, or -1 when unreachable.

Why bits: a whole maze becomes one Python int, one bit per cell, built
by a C-level bytes translation plus int(..., 2). Each BFS layer is
then four shifts and a few ANDs of that int -- all C loops over
machine words -- instead of a Python step per cell. Column masks stop
the left/right shifts from wrapping into the neighbouring row. The
frontier stops the moment it first touches E, so the layer count is
exactly the answer; an empty frontier means unreachable.

Bit order: int(bitstring, 2) puts the first cell at the top bit, so
cell i (row-major) is bit N-1-i. Moving right (i+1) is >>1, left is
<<1, down (i+C) is >>C and up is <<C.
"""

import os

# '#' -> '0', every open cell ('.', 'S', 'E') -> '1'; other bytes unused.
_TABLE = bytes(48 if b == 35 else 49 for b in range(256))


def solve_maze(rows, cols):
    """Fewest steps S->E in one maze given as a list of row bytes."""
    grid = b"".join(rows)
    total = len(grid)
    open_mask = int(grid.translate(_TABLE), 2)
    start = 1 << (total - 1 - grid.find(83))   # 'S'
    target = 1 << (total - 1 - grid.find(69))  # 'E'

    # Sources allowed to step left / right without wrapping a row.
    # Cell (r, c) is bit total-1-(r*cols+c); build the two column
    # masks by stamping one row pattern down the grid.
    row_bits = (1 << cols) - 1
    not_first_col = 0
    not_last_col = 0
    first = row_bits ^ (1 << (cols - 1))  # row pattern without column 0
    last = row_bits ^ 1                   # row pattern without column C-1
    shift = total - cols
    while shift >= 0:
        not_first_col |= first << shift
        not_last_col |= last << shift
        shift -= cols

    visited = start
    frontier = start
    steps = 0
    while frontier:
        frontier = (
            ((frontier & not_first_col) << 1)
            | ((frontier & not_last_col) >> 1)
            | (frontier << cols)
            | (frontier >> cols)
        ) & open_mask & ~visited
        steps += 1
        if frontier & target:
            return steps
        visited |= frontier
    return -1


def solve(data):
    tokens = data.split()
    count = int(tokens[0])
    answers = []
    pos = 1
    for _ in range(count):
        rows_n = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        answers.append(str(solve_maze(tokens[pos:pos + rows_n], cols)))
        pos += rows_n
    return "\n".join(answers) + "\n"


def main():
    name = next(f for f in os.listdir("/input") if f.endswith(".in"))
    with open("/input/" + name, "rb") as f:
        result = solve(f.read())
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "w", encoding="utf-8") as f:
        f.write(result)


if __name__ == "__main__":
    main()
