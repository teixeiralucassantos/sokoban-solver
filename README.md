# sokoban-solver

A Sokoban puzzle solver - built entirely from scratch - searches
the space of game states (player position plus the set of box
positions) with breadth-first search, finding the shortest sequence
of pushes and walks that gets every box onto a target.

## Decisions worth knowing

- **Why the state is (player position, box positions), not the
  whole grid**: walls and targets never move, so they're looked up
  from the static level layout instead of tracked per state. Two
  moments with the same player position and the same box positions
  are functionally identical for everything that follows, which is
  what lets BFS treat them as the same node.
- **Pushing vs. walking**: moving into an empty cell walks; moving
  into a box pushes it one further cell in the same direction, only
  legal if that cell is itself open (not a wall, not another box).
- **Why BFS finds the shortest solution**: every move costs exactly
  one step, the same unweighted-shortest-path situation as a maze -
  the first state BFS reaches where every box sits on a target is
  provably reached in the fewest possible moves.

## Usage

```python
from sokoban_solver import solve

level = ["#####", "#@$T#", "#####"]
solve(level)   # "R" - the move sequence, or None if unsolvable
```

## Tests

`pytest` (5 tests, including a navigate-around-the-box level and a
genuinely unsolvable corner-trapped box) plus an end-to-end demo: a
two-box puzzle and a puzzle requiring pushing a box in a direction
other than straight toward the target.

- `test_every_returned_move_sequence_actually_solves_its_level` is
  the strongest available correctness check - whatever the solver
  returns is independently replayed move-by-move against the level
  rules, verifying it without relying on the solver's own internal
  state representation.

## Known limitations

- No deadlock detection beyond what BFS naturally discovers by
  exhausting the state space - a level with a deeply unsolvable
  subspace could take a long time to confirm as unsolvable, since
  the search explores every reachable state before giving up.
- Explores states uninformed by any heuristic (plain BFS, not A*) -
  fine for small levels, but larger ones would benefit from a
  distance-based heuristic to search more efficiently.
