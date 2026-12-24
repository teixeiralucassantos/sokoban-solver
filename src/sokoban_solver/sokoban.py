"""A Sokoban solver - built from scratch - searches the space of
game states (player position plus the set of box positions) with
breadth-first search, finding the shortest sequence of pushes and
walks that gets every box onto a target.

## Why the state is (player position, box positions) - not just the grid

Walls and targets never move, so they don't need to be part of the
search state at all - they're looked up from the static level
layout instead. What *can* change, and therefore defines a distinct
situation the solver must track, is only where the player stands
and where every box currently sits. Two moments in the game with
the same player position and the same set of box positions are
functionally identical for everything that happens from there on,
which is exactly what lets BFS treat them as the same node and
avoid re-exploring already-seen situations.

## Pushing vs. walking

Moving in a direction either walks into an empty floor cell, or - if
a box sits there - pushes that box one cell further in the same
direction, which only succeeds if the cell beyond the box is itself
open (not a wall, not another box). A move that would push a box
into a wall or into another box is simply not a legal move from that
state, the same as walking into a wall isn't.

## Why BFS finds the shortest solution

Every move (walk or push) costs exactly one step, so this is the
same unweighted-shortest-path situation as a maze: BFS explores
states in order of how many moves it took to reach them, so the
first time it reaches a state where every box sits on a target, that
is provably the fewest moves possible.
"""

from __future__ import annotations

from collections import deque

__all__ = ["parse_level", "solve"]

_MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def parse_level(lines):
    """Returns `(walls, targets, player, boxes)`. `walls` and
    `targets` are sets of `(row, col)`; `player` is a `(row, col)`
    tuple; `boxes` is a frozenset of `(row, col)`. Recognizes `#`
    (wall), `.` (floor), `@` (player), `$` (box), `T` (target), `*`
    (box on target), `+` (player on target)."""
    walls = set()
    targets = set()
    boxes = set()
    player = None

    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            position = (row, col)
            if char == "#":
                walls.add(position)
            elif char == "T":
                targets.add(position)
            elif char == "$":
                boxes.add(position)
            elif char == "@":
                player = position
            elif char == "*":
                targets.add(position)
                boxes.add(position)
            elif char == "+":
                targets.add(position)
                player = position

    return walls, targets, player, frozenset(boxes)


def _is_free(position, walls, boxes):
    return position not in walls and position not in boxes


def solve(lines, max_states: int = 200_000):
    """Returns a string of moves (each `'U'`, `'D'`, `'L'`, `'R'`)
    that solves the level, or `None` if unsolvable within
    `max_states` explored states."""
    walls, targets, player, boxes = parse_level(lines)

    if boxes == frozenset(targets):
        return ""

    start = (player, boxes)
    visited = {start}
    queue = deque([(player, boxes, "")])
    explored = 0

    while queue:
        explored += 1
        if explored > max_states:
            return None

        current_player, current_boxes, path = queue.popleft()

        for move, (dr, dc) in _MOVES.items():
            new_player = (current_player[0] + dr, current_player[1] + dc)

            if new_player in walls:
                continue

            new_boxes = current_boxes
            if new_player in current_boxes:
                pushed_to = (new_player[0] + dr, new_player[1] + dc)
                if not _is_free(pushed_to, walls, current_boxes):
                    continue
                new_boxes = frozenset((current_boxes - {new_player}) | {pushed_to})

            state = (new_player, new_boxes)
            if state in visited:
                continue
            visited.add(state)

            new_path = path + move
            if new_boxes == frozenset(targets):
                return new_path

            queue.append((new_player, new_boxes, new_path))

    return None
