from sokoban_solver import parse_level, solve


def _replay_and_check(lines, moves):
    """Independently replays a move string against the level,
    verifying correctness without relying on the solver's own
    internal state representation."""
    walls, targets, player, boxes = parse_level(lines)
    boxes = set(boxes)
    directions = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
    for move in moves:
        dr, dc = directions[move]
        new_player = (player[0] + dr, player[1] + dc)
        if new_player in walls:
            return False
        if new_player in boxes:
            pushed_to = (new_player[0] + dr, new_player[1] + dc)
            if pushed_to in walls or pushed_to in boxes:
                return False
            boxes.discard(new_player)
            boxes.add(pushed_to)
        player = new_player
    return boxes == targets


class TestBasicSolving:
    def test_solves_a_single_push_level(self):
        level = ["#####", "#@$T#", "#####"]
        moves = solve(level)
        assert moves is not None
        assert _replay_and_check(level, moves)

    def test_an_already_solved_level_needs_zero_moves(self):
        level = ["#####", "#@*##", "#####"]
        assert solve(level) == ""

    def test_solves_a_level_requiring_navigation_around_the_box(self):
        level = [
            "#######",
            "#.....#",
            "#.$.T.#",
            "#..@..#",
            "#.....#",
            "#######",
        ]
        moves = solve(level)
        assert moves is not None
        assert _replay_and_check(level, moves)


class TestUnsolvableLevels:
    def test_reports_none_for_a_box_trapped_against_walls(self):
        """A box with walls on two adjacent sides forming a corner
        can never be pushed again in either blocked direction - if
        neither remaining direction leads to a target-reachable
        configuration, the level is genuinely unsolvable."""
        level = [
            "#####",
            "#@$##",
            "##.##",
            "##T##",
            "#####",
        ]
        assert solve(level) is None


class TestMoveSequenceValidity:
    def test_every_returned_move_sequence_actually_solves_its_level(self):
        """The core correctness property: whatever move sequence
        the solver returns, independently replaying it against the
        level (walking and pushing exactly as the rules dictate)
        must end with every box on a target."""
        levels = [
            ["#####", "#@$T#", "#####"],
            ["#######", "#.....#", "#.$.T.#", "#..@..#", "#.....#", "#######"],
        ]
        for level in levels:
            moves = solve(level)
            assert moves is not None
            assert _replay_and_check(level, moves)
