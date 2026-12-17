# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/adithyafarhan182-bot/fastest-maze-solver-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/adithyafarhan182-bot/fastest-maze-solver-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Entry for the make.fun bounty
[Fastest Python 3.13 Maze Shortest-Path Solver](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447).
New to make.fun? Join with this referral: https://make.fun/r/mgwpv082

`main.py` reads every maze in `/input/<id>.in` (honouring
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` for the local grader) and writes
one shortest-path length per maze to `/output/<id>.out`, or `-1` when the
exit is unreachable. Python 3.13 standard library only.

## How it works

Two exact breadth-first searches, picked per maze from cheap statistics
(wall density, Manhattan distance, predicted frontier width):

- **Whole-grid bitset BFS** for open mazes with a wide frontier: the grid
  becomes one big integer (the newline column is a zero bit, so shifts
  never wrap between rows) and each BFS level is a handful of C-level
  big-int shifts/ands. The integer is oriented so the start sits on the
  high-bit side and the operands shrink as the search advances.
- **List-grid BFS** for dense, corridor-like, thin or short mazes:
  level-by-level frontier lists over a flat list of 0/1 cells with guard
  rows, marking cells in place.

A wall-free maze is answered directly with the Manhattan distance. When
the choice is not obvious, the bitset search runs a 48-level probe: if
the frontier stayed narrow (a serpentine or twisted path, where bitset
levels would be ruinous), its exact BFS state is handed over to the list
BFS; if the frontier is wide, the bitset runs to the end.
