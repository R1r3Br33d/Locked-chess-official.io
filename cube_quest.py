"""Cube Quest: a circuit of self-generated multiple-choice quests.

Each round invents a chess position in which White's king has just been
attacked, then solves it through eight linked cells:

    When-What > When-Who > Why-When > Why-Who   (Reason)
    Goal > Plan > Execute > How                 (Ruling)

The right answers are worked out from the board, not stored in advance.

    python cube_quest.py              play one round
    python cube_quest.py --auto       watch the circuit solve itself
    python cube_quest.py --rounds 3   play several rounds
    python cube_quest.py --seed 7     repeat a particular round
"""
import argparse
import random
from collections import namedtuple

STRAIGHT = [(0, 1), (0, -1), (1, 0), (-1, 0)]
DIAGONAL = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
JUMPS = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
SLIDES = {'rook': STRAIGHT, 'bishop': DIAGONAL, 'queen': STRAIGHT + DIAGONAL}
DIRECTIONS = {(0, 1): 'up', (0, -1): 'down', (1, 0): 'right', (-1, 0): 'left',
              (1, 1): 'up-right', (-1, 1): 'up-left',
              (1, -1): 'down-right', (-1, -1): 'down-left'}
SQUARES = [(x, y) for x in range(8) for y in range(8)]

# wrong maps each wrong option to the reason it is ruled out.
Quest = namedtuple('Quest', 'cell question right wrong')


def name(square):
    return 'ABCDEFGH'[square[0]] + str(square[1] + 1)


def reach(kind, start, occupied):
    """Squares a piece attacks from start; sliding pieces stop at the first piece."""
    x, y = start
    if kind in SLIDES:
        found = set()
        for dx, dy in SLIDES[kind]:
            square = (x + dx, y + dy)
            while square in SQUARES:
                found.add(square)
                if square in occupied:
                    break
                square = (square[0] + dx, square[1] + dy)
        return found
    steps = JUMPS if kind == 'knight' else STRAIGHT + DIAGONAL
    return {(x + dx, y + dy) for dx, dy in steps} & set(SQUARES)


def between(a, b):
    """Squares strictly between a and b when they share a line."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx and dy and abs(dx) != abs(dy):
        return set()
    count = max(abs(dx), abs(dy))
    return {(a[0] + dx // count * i, a[1] + dy // count * i) for i in range(1, count)}


class Position:
    """Turn 1: White's knight moves. Turn 2: a Black piece attacks White's king."""

    def __init__(self, rng):
        while True:
            self.kind = rng.choice(['rook', 'bishop', 'queen'])
            (self.king, self.black_king, self.knight_from,
             self.attacker_from) = rng.sample(SQUARES, 4)
            if self._make_moves(rng):
                return

    def _make_moves(self, rng):
        king, black_king = self.king, self.black_king
        before = {king, black_king, self.knight_from, self.attacker_from}
        if (black_king in reach('king', king, before)
                or black_king in reach('knight', self.knight_from, before)
                or king in reach(self.kind, self.attacker_from, before)):
            return False

        moves = sorted(reach('knight', self.knight_from, before) - before)
        if not moves:
            return False
        self.knight = rng.choice(moves)
        middle = {king, black_king, self.knight, self.attacker_from}
        if (black_king in reach('knight', self.knight, middle)
                or king in reach(self.kind, self.attacker_from, middle)):
            return False

        moves = []
        for square in sorted(reach(self.kind, self.attacker_from, middle) - middle):
            after = {king, black_king, self.knight, square}
            # The attacker's move must be the only cause of the attack.
            if (king in reach(self.kind, square, after)
                    and self.knight_from not in between(square, king)):
                moves.append(square)
        if not moves:
            return False
        self.attacker = rng.choice(moves)
        # Capturing also works, but would blur the "escape" and "attack" motives.
        self.safe = [s for s in sorted(reach('king', king, set()))
                     if s != self.attacker and self.danger(s) is None]
        return bool(self.safe)

    def danger(self, square):
        """Why White's king can't move to square, or None if it is safe."""
        if square not in reach('king', self.king, set()):
            return 'the king moves only 1 square'
        if square == self.knight:
            return "White's own knight is there"
        if square in reach('king', self.black_king, set()):
            return "Black's king guards it"
        occupied = {square, self.black_king, self.knight, self.attacker}
        if square != self.attacker and square in reach(self.kind, self.attacker, occupied):
            return "Black's {} still attacks it".format(self.kind)
        return None

    def draw(self):
        pieces = {self.king: 'K', self.knight: 'N', self.black_king: 'k',
                  self.attacker: self.kind[0]}
        rows = ['  {}  {}'.format(y + 1, ' '.join(pieces.get((x, y), '.') for x in range(8)))
                for y in range(7, -1, -1)]
        return '\n'.join(rows + ['     A B C D E F G H',
                                 '  CAPITALS = White, small letters = Black'])


def make_quests(p, rng):
    kind, king = p.kind, name(p.king)
    start, end = name(p.attacker_from), name(p.attacker)
    target = rng.choice(p.safe)
    step = (target[0] - p.king[0], target[1] - p.king[1])
    way = DIRECTIONS[step]
    others = rng.sample([d for d in DIRECTIONS.values() if d != way], 3)

    unsafe = [s for s in SQUARES if s != p.king and p.danger(s)]
    near = [s for s in unsafe if s in reach('king', p.king, set())]
    far = [s for s in unsafe if s not in near
           and max(abs(s[0] - p.king[0]), abs(s[1] - p.king[1])) == 2]
    rng.shuffle(near)
    rng.shuffle(far)
    bad_squares = (near + far)[:3]

    how = 'Move the {}: {} {} to {}, {}'.format
    escape = "to escape Black's {}".format(kind)
    return [
        Quest('When-What', 'What happened just before the king was attacked?',
              "Black's {} moved {} to {}".format(kind, start, end), {
                  "White's knight moved {} to {}".format(name(p.knight_from), name(p.knight)):
                      'that was turn 1, one turn earlier',
                  "Black's {} moved {} to {}".format(kind, end, start):
                      'that is the move in reverse',
                  "White's king moved to {}".format(king): 'the king has not moved'}),
        Quest('When-Who', 'Who acted first?', "White's knight", {
            "Black's {}".format(kind): 'it acted on turn 2',
            "White's king": 'it has not moved',
            "Black's king": 'it has not moved'}),
        Quest('Why-When', 'Why is the king attacked now, and not before?',
              'The {} reaches {} from {}, but could not from {}'.format(kind, king, end, start), {
                  "White's knight moved out of the way": 'the knight was never on that line',
                  'The king stepped into the attack': 'the king has not moved',
                  'It was already attacked on turn 1': 'nothing attacked it on turn 1'}),
        Quest('Why-Who', 'Whose motive explains the attack?',
              "Black's: to threaten White's king", {
                  "White's: to threaten Black's king": "White does not attack Black's king",
                  "White's: to give up its own king": 'White did not make the attacking move',
                  "Black's: to protect White's king": 'the move attacks that king'}),
        Quest('Goal', 'What result does White need?', "White's king is no longer attacked", {
            "Black's {} returns to {}".format(kind, start): "White can't make Black's moves",
            "White's knight returns to {}".format(name(p.knight_from)):
                'the king would still be attacked',
            'Nothing changes': 'the king would still be attacked'}),
        Quest('Plan', 'Which square is safe for the king?', name(target),
              {name(s): p.danger(s) for s in bad_squares}),
        Quest('Execute', 'Which way does the king move from {} to {}?'.format(king, name(target)),
              '1 ' + way, {'1 ' + d: 'that does not lead to ' + name(target) for d in others}),
        Quest('How', 'Which ruling joins the whole circuit?',
              how('king', '1 square', way, name(target), escape), {
                  how('king', '2 squares', way, name(target), escape): 'wrong number: a king moves 1',
                  how('king', '1 square', others[0], name(target), escape): 'wrong direction',
                  how('king', '1 square', way, name(target), "to attack Black's " + kind):
                      'wrong reason: the goal was safety'}),
    ]


def ask(quest, rng, auto):
    """Repeat a quest until it is solved. Return True if the first answer was right."""
    options = [quest.right] + list(quest.wrong)
    rng.shuffle(options)
    print('\n[{}] {}'.format(quest.cell, quest.question))
    for letter, option in zip('abcd', options):
        print('  {}) {}'.format(letter, option))
    if auto:
        for letter, option in zip('abcd', options):
            if option in quest.wrong:
                print('     rule out {}: {}'.format(letter, quest.wrong[option]))
        print('  => {}) {}'.format('abcd'[options.index(quest.right)], quest.right))
        return True
    first = True
    while True:
        answer = input('  Your answer (a-d, q to quit): ').strip().lower()
        if answer == 'q':
            raise EOFError
        if len(answer) != 1 or answer not in 'abcd':
            print('  Please type a, b, c or d.')
            continue
        choice = options['abcd'.index(answer)]
        if choice == quest.right:
            print('  Correct.')
            return first
        print('  Not that one: {}. Try again.'.format(quest.wrong[choice]))
        first = False


def main():
    parser = argparse.ArgumentParser(description='A circuit of self-generated quests.')
    parser.add_argument('--auto', action='store_true', help='let the circuit solve itself')
    parser.add_argument('--rounds', type=int, default=1, help='number of rounds (default 1)')
    parser.add_argument('--seed', type=int, help='repeat a particular set of rounds')
    args = parser.parse_args()
    rng = random.Random(args.seed)
    missed = {}
    try:
        for number in range(1, args.rounds + 1):
            p = Position(rng)
            print('\n=== Quest {} ===\n{}'.format(number, p.draw()))
            print("  Turn 1: White's knight {} to {}".format(name(p.knight_from), name(p.knight)))
            print("  Turn 2: Black's {} {} to {}".format(
                p.kind, name(p.attacker_from), name(p.attacker)))
            print("  Turn 3: White to move. The king on {} is attacked.".format(name(p.king)))
            for quest in make_quests(p, rng):
                if not ask(quest, rng, args.auto):
                    missed[quest.cell] = missed.get(quest.cell, 0) + 1
            print('\nQuest solved: the king is safe.')
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')
    if missed:
        print('Practice next: ' + max(missed, key=missed.get))


if __name__ == '__main__':
    main()
