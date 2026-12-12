"""Maze solver for make.fun bounty
u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142

Reads a batch of mazes from the single .in file in $MAKEFUN_INPUT_DIR (or
/input): first line T, then per maze a line "R C" and R lines of C
characters ('.' open, '#' wall, 'S' start, 'E' exit). Writes one answer
per maze to $MAKEFUN_OUTPUT_DIR/<id>.out (or /output): the fewest steps
from S to E moving up/down/left/right, or -1 when E cannot be reached.

Method: each maze is kept as one flat bytes block with stride C + 1, its
newlines turned into walls so left/right steps can never wrap a row, and a
wall row padded above and below so neighbour indices are always in range
and the search needs no bounds checks. Breadth-first search level by level
over a list-backed queue with a bytearray of visited marks, stopping the
moment E is reached.
"""

import os
import sys


def solve_maze(grid, stride, start, goal):
    # grid: bytes, '#' walls (row separators and padding rows included),
    # stride = C + 1. Padding keeps every neighbour index inside the grid.
    seen = bytearray(len(grid))
    seen[start] = 1
    queue = [start]
    head = 0
    steps = 0
    wall = 35  # '#'
    append = queue.append
    while head < len(queue):
        steps += 1
        level_end = len(queue)
        while head < level_end:
            pos = queue[head]
            head += 1
            for nb in (pos - 1, pos + 1, pos - stride, pos + stride):
                if not seen[nb] and grid[nb] != wall:
                    if nb == goal:
                        return steps
                    seen[nb] = 1
                    append(nb)
    return -1


def solve(data):
    lines = data.split(b'\n')
    t = int(lines[0])
    answers = []
    idx = 1
    for _ in range(t):
        r, c = lines[idx].split()
        r = int(r)
        c = int(c)
        idx += 1
        rows = lines[idx:idx + r]
        idx += r
        # Flat block with '#' separators and padding rows: stride c + 1,
        # no row wrapping, neighbour indices always in range.
        pad = b'#' * (c + 1)
        grid = pad + b'#'.join(rows) + b'#' + pad
        start = grid.index(83)   # 'S'
        goal = grid.index(69)    # 'E'
        answers.append(str(solve_maze(grid, c + 1, start, goal)))
    return "\n".join(answers) + "\n"


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = [nm for nm in os.listdir(in_dir) if nm.endswith('.in')]
        names.sort()
        in_path = os.path.join(in_dir, names[0])
        stem = names[0][:-3]
        out_path = os.path.join(out_dir, stem + '.out')
    with open(in_path, 'rb') as fh:
        data = fh.read()
    ans = solve(data)
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    with open(out_path, 'w') as fh:
        fh.write(ans)


if __name__ == '__main__':
    main()
