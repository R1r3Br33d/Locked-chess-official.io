"""Cube Quest: a circuit of self-generated multiple-choice quests.

Each quest is a chess position in which White's king has just been attacked,
solved through eight linked cells:

    When-What > When-Who > Why-When > Why-Who   (Reason)
    Goal > Plan > Execute > How                 (Ruling)

The circuit is a loop: White makes the move that How decided, Black replies on
the same board, and that reply becomes the next When-What. The right answers
are worked out from the board, not stored in advance.

Right first answers earn ore. Three ores smelt into a trait coin, and spending a
coin removes every wrong option its trait can see. During a quest, type:

    purse          show ores, coins and recipes
    smelt guard    turn ore into a Guard coin
    spend guard    use a Guard coin on this question
    craft guard    use Guard coins to raise the trait a level, for good
    self           show your genotype
    use guard      use the trait's level, without spending a coin

A question you miss sinks one level, down to 5. A platelet is an extra quest on your lowest
question, and solving it first time lets the crane lift it a level. Your purse remembers what
has sunk, and --crane plays platelets until everything is level again.

Levels cost 1, 2, then 3 coins. Level 1 counts the wrong options a trait can see,
level 2 removes one of them, and level 3 removes them all. Levels 2 and 3 remove
options once per round for each trait.

Your genotype has one gene per trait, written as two letters such as Oo. The
first is a capital once you have learned the trait by playing (7 of your last 8
chances), and the second once you have crafted it. One capital is enough to
carry the trait. Learned genes can be lost again.

Traits come in pairs: history (order, record), movement (direction, number),
threat (line, guard) and will (side, purpose). Carrying both traits bonds the
pair, shown as Oo=Rr instead of Oo-rr. Once per round, 'use history' then removes
one wrong option that either trait can see.

Each pair is a chromosome with two strands, one for the learned letters and one
for the crafted letters. Your phenotype is what the genes do: the traits you
carry, and how well a mind with those traits solves each cell.

    python cube_quest.py              play one round
    python cube_quest.py --rounds 5   play on; platelet quests patch the cells you miss
    python cube_quest.py --blocks     choose how to answer an attack, then weigh it up
    python cube_quest.py --blocks guard    only rounds where you guard before the attack
    python cube_quest.py --auto       see each quest solved, with reasons
    python cube_quest.py --evolve     watch minds evolve the traits that solve quests
    python cube_quest.py --self       show your chromosomes, genes and phenotype
    python cube_quest.py --distribution    see what your purse holds, and each item's share
    python cube_quest.py --compass    see your next step: see, test, earn or check
    python cube_quest.py --cross      breed with a random partner, or with another purse file
    python cube_quest.py --learn line practise one gene until you learn it
    python cube_quest.py --alter line see what changing a gene would do (nothing is saved)
    python cube_quest.py --self --evolve   evolve minds that descend from you
    python cube_quest.py --seed 7     repeat a particular run
"""
import argparse
import copy
import itertools
import json
import os
import random
from collections import Counter, namedtuple
from pathlib import Path

STRAIGHT = [(0, 1), (0, -1), (1, 0), (-1, 0)]
DIAGONAL = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
JUMPS = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
SLIDES = {'rook': STRAIGHT, 'bishop': DIAGONAL, 'queen': STRAIGHT + DIAGONAL}
DIRECTIONS = {(0, 1): 'up', (0, -1): 'down', (1, 0): 'right', (-1, 0): 'left',
              (1, 1): 'up-right', (-1, 1): 'up-left',
              (1, -1): 'down-right', (-1, -1): 'down-left'}
SQUARES = [(x, y) for x in range(8) for y in range(8)]
BOARD = frozenset(SQUARES)

# A trait is one check a mind can make. Each wrong option names one check it fails.
TRAITS = {'order': 'check which event came first',
          'record': 'check that it really happened',
          'direction': 'check which way it moved',
          'number': 'check how far it moved',
          'line': 'check the line of attack',
          'guard': 'check whether a square is taken or guarded',
          'side': 'check whose move it is',
          'purpose': 'check that it serves the goal'}
# A habit answers without checking anything.
HABITS = {'first': 'always pick the first option',
          'longest': 'always pick the longest option'}

# Ore earned by a right first answer in each cell.
ORES = {'When-What': ('mercury', 'nickel'), 'When-Who': ('mercury', 'gold'),
        'Why-When': ('silver', 'mercury'), 'Why-Who': ('silver', 'gold'),
        'Goal': ('titanium',), 'Plan': ('titanium',),
        'Execute': ('tungsten',), 'How': ('tungsten',),
        'Behavior': ('nickel',), 'Warning': ('titanium',), 'Response': ('tungsten',)}
BLOCK_CELLS = ('Behavior', 'Warning', 'Response')     # asked only in --blocks rounds
METALS = ('gold', 'silver', 'titanium', 'nickel', 'mercury', 'tungsten')
RECIPES = {'order': {'mercury': 2, 'silver': 1}, 'record': {'nickel': 2, 'gold': 1},
           'direction': {'titanium': 2, 'nickel': 1}, 'number': {'tungsten': 2, 'nickel': 1},
           'line': {'titanium': 2, 'tungsten': 1}, 'guard': {'tungsten': 3},
           'side': {'gold': 2, 'mercury': 1}, 'purpose': {'silver': 2, 'gold': 1}}

# What each trait level does. Reaching level n costs n coins of that trait.
LEVELS = ('not crafted', 'counts what it sees', 'removes one, once per round',
          'removes all it sees, once per round')

PAIRS = {'history': ('order', 'record'), 'movement': ('direction', 'number'),
         'threat': ('line', 'guard'), 'will': ('side', 'purpose')}

# Emotions by mood. mood_furnace.py smelts these coins, and the purse keeps them.
MOODS = {'bright': ('excited', 'happy'), 'steady': ('brave', 'calm', 'proud'),
         'tense': ('afraid', 'angry', 'nervous'), 'low': ('bored', 'lonely', 'sad', 'tired')}
EMOTIONS = tuple(emotion for emotions in MOODS.values() for emotion in emotions)
# The crane lifts quest cells, the nine word classes of word_class.py, and the four sizes of
# flake in rawling_mates.py.
CLASSES = ('noun', 'pronoun', 'determiner', 'adjective', 'verb', 'adverb', 'preposition',
           'conjunction', 'interjection')
FLAKES = ('chunks', 'grains', 'fines', 'dust')
LIFTABLE = tuple(ORES) + CLASSES + FLAKES
DEEPEST = 5     # how far a missed question can sink
CRAFTS = ('blob', 'lithium')    # what the furnace makes from full sets of mood coins
# The metal each question pays, from the faces of the cube.
ASKS = {'Who': 'gold', 'What': 'nickel', 'When': 'mercury', 'Where': 'titanium',
        'Why': 'silver', 'How': 'tungsten'}
PURSE_FILE = Path.home() / '.cube_quest_purse.json'

# A gene is learned after HITS right answers in the last CHANCES that tested it.
CHANCES, HITS = 8, 7

# Ways to face an attack: (argument for, argument against, question to ask).
# Guard comes before the attack, and the other four answer it.
# These are opinions, so the game never scores them.
BEHAVIORS = {
    'evade': ('The king should leave, because no one is hurt.',
              'Leaving is not enough, because the attacker is still free.',
              'Who is left in danger if I go?'),
    'shield': ('A friend should stand between them, because the king needs help.',
               'A friend should not be put at risk to protect someone else.',
               'Did the shield agree to it?'),
    'capture': ('The attacker may be taken, because the threat must end.',
                'Capture does harm in order to stop harm.',
                'Is this more force than needed?'),
    'sacrifice': ('A piece may be given up, because it saves what matters most.',
                  "No piece should be given up, because the loss can't be undone.",
                  'Is it mine to give up?'),
    'guard': ('The square should be guarded early, because prevention is safer.',
              'Guarding early is not needed, because the danger may not be real.',
              'Am I guarding someone, or only afraid?')}
ANSWERS = ('capture', 'evade', 'sacrifice', 'shield')

# wrong maps each wrong option to (the reason it is ruled out, the trait that sees it).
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
            while square in BOARD:
                found.add(square)
                if square in occupied:
                    break
                square = (square[0] + dx, square[1] + dy)
        return found
    steps = JUMPS if kind == 'knight' else STRAIGHT + DIAGONAL
    return {(x + dx, y + dy) for dx, dy in steps} & BOARD


def between(a, b):
    """Squares strictly between a and b when they share a line."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx and dy and abs(dx) != abs(dy):
        return set()
    count = max(abs(dx), abs(dy))
    return {(a[0] + dx // count * i, a[1] + dy // count * i) for i in range(1, count)}


class Position:
    """Turn 1: a White piece moves. Turn 2: a Black piece attacks White's king."""

    attacked = True

    def __init__(self, rng):
        while not self._start(rng):
            pass

    def _start(self, rng):
        """Try a random position in which White's knight moves first."""
        self.kind = rng.choice(['rook', 'bishop', 'queen'])
        self.king, self.black_king, start, self.attacker = rng.sample(SQUARES, 4)
        before = {self.king, self.black_king, start, self.attacker}
        if (self.black_king in reach('king', self.king, before)
                or self.black_king in reach('knight', start, before)
                or self.king in reach(self.kind, self.attacker, before)):
            return False
        moves = sorted(reach('knight', start, before) - before)
        if not moves:
            return False
        self.knight = rng.choice(moves)
        occupied = {self.king, self.black_king, self.knight, self.attacker}
        if (self.black_king in reach('knight', self.knight, occupied)
                or self.king in reach(self.kind, self.attacker, occupied)):
            return False
        self.first = ('knight', start, self.knight)
        return self._attack(rng)

    def follow(self, rng):
        """The position after White's escape and Black's next attack, or None."""
        after = copy.copy(self)
        after.king = self.target
        after.first = ('king', self.king, self.target)
        return after if after._attack(rng) else None

    def _attack(self, rng):
        """Make a Black move that attacks the king but leaves it an escape."""
        start = self.attacker
        others = {self.king, self.black_king, self.knight}
        choices = []
        for square in sorted(reach(self.kind, start, others) - others):
            # The attacker's move must be the only cause of the attack.
            if (self.king not in reach(self.kind, square, others)
                    or (self.first[0] == 'knight'
                        and self.first[1] in between(square, self.king))):
                continue
            self.attacker = square
            # Capturing also works, but would blur the "escape" and "attack" motives.
            safe = [s for s in sorted(reach('king', self.king, others))
                    if s != square and self.danger(s) is None]
            if safe:
                choices.append((square, safe))
        self.attacker_from = self.attacker = start
        if not choices:
            return False
        self.attacker, safe = rng.choice(choices)
        self.target = rng.choice(safe)
        return True

    def danger(self, square):
        """(reason, trait) if White's king can't move to square, or None if it is safe."""
        if square not in reach('king', self.king, ()):
            return 'the king moves only 1 square', 'number'
        if square == self.knight:
            return "White's own knight is there", 'guard'
        if square in reach('king', self.black_king, ()):
            return "Black's king guards it", 'guard'
        occupied = {square, self.black_king, self.knight, self.attacker}
        if square != self.attacker and square in reach(self.kind, self.attacker, occupied):
            return "Black's {} still attacks it".format(self.kind), 'line'
        return None

    def draw(self):
        return draw_board({self.king: 'K', self.knight: 'N', self.black_king: 'k',
                           self.attacker: self.kind[0]})

    def story(self):
        return ["White's {} {} to {}".format(self.first[0], *map(name, self.first[1:])),
                "Black's {} {} to {}".format(
                    self.kind, name(self.attacker_from), name(self.attacker))]


def draw_board(pieces):
    rows = ['  {}  {}'.format(y + 1, ' '.join(pieces.get((x, y), '.') for x in range(8)))
            for y in range(7, -1, -1)]
    return '\n'.join(rows + ['     A B C D E F G H',
                             '  CAPITALS = White, small letters = Black'])


class Defence:
    """An attack on White's king that exactly one behavior can answer.

    A shield is a blocking piece the king can defend. If the king can't take
    back when the blocker is captured, the block is a sacrifice.
    """

    attacked = True

    def __init__(self, rng, behavior=None):
        self.behavior = behavior or rng.choice(ANSWERS)
        while not self._start(rng):
            pass

    def _start(self, rng):
        self.kind = rng.choice(['rook', 'bishop', 'queen'])
        self.helper_kind = rng.choice(['knight', 'bishop', 'rook'])
        self.king, self.black_king, self.helper, self.attacker = rng.sample(SQUARES, 4)
        pieces = {self.king, self.black_king, self.helper, self.attacker}
        if (self.king not in reach(self.kind, self.attacker, pieces)
                or self.black_king in reach('king', self.king, ())
                or self.black_king in reach(self.helper_kind, self.helper, pieces)):
            return False
        self.moves = {}     # behavior: [(from, to), ...]
        self.failures = {}  # (from, to): why the move does not work
        for start, end in self._possible():
            problem = self._problem(start, end)
            if problem:
                self.failures[start, end] = problem
            else:
                self.moves.setdefault(self._classify(start, end), []).append((start, end))
        if set(self.moves) != {self.behavior} or len(self.failures) < 3:
            return False
        return self._came_from(rng)

    def _came_from(self, rng):
        """Choose where the attacker's last move began, somewhere that did not attack the king."""
        others = {self.king, self.black_king, self.helper}
        origins = [s for s in sorted(reach(self.kind, self.attacker, others) - others)
                   if self.king not in reach(self.kind, s, others)]
        if origins:
            self.attacker_from = rng.choice(origins)
        return bool(origins)

    def _possible(self):
        own = {self.king, self.helper}
        pieces = own | {self.black_king, self.attacker}
        for kind, start in (('king', self.king), (self.helper_kind, self.helper)):
            for end in sorted(reach(kind, start, pieces) - own):
                yield start, end

    def _problem(self, start, end):
        """(reason, trait) if the king would still be attacked, or None."""
        if start == self.king and end in reach('king', self.black_king, ()):
            return "Black's king guards that square", 'guard'
        if end == self.attacker:
            return None
        king = end if start == self.king else self.king
        helper = end if start == self.helper else self.helper
        if king in reach(self.kind, self.attacker, {king, helper, self.black_king}):
            return 'the king would still be attacked', 'line'
        return None

    def _classify(self, start, end):
        if end == self.attacker:
            return 'capture'
        if start == self.king:
            return 'evade'
        defended = (end in reach('king', self.king, ())
                    and end not in reach('king', self.black_king, ()))
        return 'shield' if defended else 'sacrifice'

    def draw(self):
        letter = {'knight': 'N', 'bishop': 'B', 'rook': 'R'}[self.helper_kind]
        return draw_board({self.king: 'K', self.helper: letter, self.black_king: 'k',
                           self.attacker: self.kind[0]})

    def story(self):
        return ["Black's {} {} to {}".format(
            self.kind, name(self.attacker_from), name(self.attacker))]


class Threat(Defence):
    """A board where Black can attack White's king next turn from exactly one safe square.

    White has one move to guard that square, so that an attacker landing there
    can be taken.
    """

    attacked = False

    def __init__(self, rng):
        super().__init__(rng, 'guard')

    def _start(self, rng):
        self.kind = rng.choice(['rook', 'bishop', 'queen'])
        self.helper_kind = rng.choice(['knight', 'bishop', 'rook'])
        self.king, self.black_king, self.helper, self.attacker = rng.sample(SQUARES, 4)
        near_king, near_black = reach('king', self.king, ()), reach('king', self.black_king, ())
        # No piece may be in danger yet, and only the attacker can cause a check.
        if (self.black_king in near_king or self.attacker in near_king
                or self.helper in near_black
                or self.king in reach(self.kind, self.attacker, {self.king, self.helper})
                or self.helper in reach(self.kind, self.attacker, self._pieces(self.helper))
                or self.attacker in reach(self.helper_kind, self.helper,
                                          self._pieces(self.helper))
                or self._checks_black(self.helper)):
            return False
        open_squares = self._open(self.helper)
        if len(open_squares) != 1 or open_squares & near_black:
            return False
        self.square, = open_squares
        self.moves, self.failures = {'guard': []}, {}
        for end in sorted(reach(self.helper_kind, self.helper, self._pieces(self.helper))
                          - {self.king}):
            self._judge(end, near_king, near_black)
        return (bool(self.moves['guard']) and len(self.failures) >= 3
                and len(self._decoys()) >= 3 and self._came_from(rng))

    def _pieces(self, helper):
        return {self.king, self.black_king, self.attacker, helper}

    def _checks_black(self, helper):
        """Whether White's helper would attack Black's king if the attacker moved."""
        return self.black_king in reach(self.helper_kind, helper, {self.king, self.black_king})

    def _checks(self, square, helper):
        """Whether the attacker would attack the king from this square."""
        return self.king in reach(self.kind, square, {self.king, self.black_king, helper})

    def _covers(self, square, helper):
        """Whether White could take an attacker on this square."""
        by_helper = square != helper and square in reach(
            self.helper_kind, helper, {self.king, self.black_king, square})
        by_king = (square in reach('king', self.king, ())
                   and square not in reach('king', self.black_king, ()))
        return by_helper or by_king

    def _landings(self, helper):
        """Squares the attacker could move to next."""
        return (reach(self.kind, self.attacker, self._pieces(helper))
                - {self.king, self.black_king})

    def _open(self, helper):
        """Squares from which the attacker could attack the king without being taken."""
        return {s for s in self._landings(helper)
                if self._checks(s, helper) and not self._covers(s, helper)}

    def _judge(self, end, near_king, near_black):
        """File a helper move under moves or failures. Unclear cases are left out."""
        if self.king in reach(self.kind, self.attacker, self._pieces(end)):
            self.failures[self.helper, end] = ('that uncovers an attack on the king', 'line')
        elif self._checks_black(end):
            return
        elif self.square in self._open(end):
            self.failures[self.helper, end] = (
                '{} is still not guarded'.format(name(self.square)), 'guard')
        elif end == self.square or not self._covers(self.square, end):
            return
        elif end in near_black | self._landings(end):
            if end not in near_king:
                self.failures[self.helper, end] = ('Black could take the piece there', 'guard')
        elif not self._open(end):
            self.moves['guard'].append((self.helper, end))

    def _decoys(self):
        """Squares that are not the threat, each with its reason."""
        landings, found = self._landings(self.helper), {}
        for square in SQUARES:
            if square in self._pieces(self.helper) or square == self.square:
                continue
            if square in landings:
                found[square] = (('White could take it there', 'guard')
                                 if self._checks(square, self.helper) else
                                 ('from there it would not attack the king', 'line'))
            elif self._checks(square, self.helper):
                found[square] = ("Black's {} can't get there in one move".format(self.kind),
                                 'direction')
        return found


def guard_quests(p, rng):
    """The two scored quests for a Threat."""
    decoys = p._decoys()
    # Use a different reason for each wrong square where the board allows it.
    order = rng.sample(sorted(decoys), len(decoys))
    firsts = {decoys[square]: square for square in order}
    chosen = (list(firsts.values()) + [s for s in order if s not in firsts.values()])[:3]
    land = 'The piece lands on {}'.format
    move = 'The piece on {} moves to {}'.format
    good = rng.choice(p.moves['guard'])
    bad = rng.sample(sorted(p.failures), 3)
    return [
        Quest('Warning', "Where could Black's {} attack the king next turn, without being "
              'taken?'.format(p.kind), land(name(p.square)),
              {land(name(s)): decoys[s] for s in chosen}),
        Quest('Response', 'Which move guards {} in time?'.format(name(p.square)),
              move(*map(name, good)), {move(*map(name, m)): p.failures[m] for m in bad})]


def block_board(rng, behavior='any'):
    """A board for one of the five behaviors."""
    if behavior == 'any':
        behavior = rng.choice(sorted(BEHAVIORS))
    return Threat(rng) if behavior == 'guard' else Defence(rng, behavior)


def block_quests(p, rng):
    """The two scored quests for a Defence or a Threat."""
    if p.behavior == 'guard':
        return guard_quests(p, rng)
    why = {'evade': ('every square the king can reach is attacked or taken', 'guard'),
           'capture': ('no White piece can safely take the attacker', 'line'),
           'shield': ('no White piece can block on a square the king defends', 'line'),
           'sacrifice': ('no White piece can block on an undefended square', 'line')}
    says = {'evade': 'Evade: move the king away',
            'capture': 'Capture: take the attacker',
            'shield': 'Shield: block, with the king defending the blocker',
            'sacrifice': 'Sacrifice: block with a piece that will be lost'}
    move = 'The piece on {} moves to {}'.format
    good = rng.choice(p.moves[p.behavior])
    bad = rng.sample(sorted(p.failures), 3)
    return [
        Quest('Behavior', 'Only one behavior can answer this attack. Which?', says[p.behavior],
              {says[b]: why[b] for b in ANSWERS if b != p.behavior}),
        Quest('Response', 'Which move carries it out?', move(*map(name, good)),
              {move(*map(name, m)): p.failures[m] for m in bad})]


def reflect(behavior, rng, auto=False):
    """An unscored moral question: every answer is accepted and meets its best reply."""
    case_for, case_against, question = BEHAVIORS[behavior]
    options = [case_for, case_against]
    rng.shuffle(options)
    print('\n[Morality] Which argument about "{}" do you find stronger?'.format(behavior))
    for letter, option in zip('ab', options):
        print('  {}) {}'.format(letter, option))
    if not auto:
        answer = ''
        while answer not in ('a', 'b'):
            answer = input('  Your view (a or b, q to quit): ').strip().lower()
            if answer == 'q':
                raise EOFError
        print('  The best reply: ' + options['ba'.index(answer)])
    print('  Ask yourself: ' + question)
    print('  There is no wrong answer here, so no ore is given.')


def make_quests(p, rng):
    """The eight linked quests for a position.

    Options are worded to the same length wherever possible, so that a player
    can't spot the right one by its length. Pieces are named by their square.
    """
    kind, king, target, knight = p.kind, name(p.king), name(p.target), name(p.knight)
    start, end = name(p.attacker_from), name(p.attacker)
    mover, first_from, first_to = p.first[0], name(p.first[1]), name(p.first[2])
    way = DIRECTIONS[(p.target[0] - p.king[0], p.target[1] - p.king[1])]
    others = rng.sample([d for d in DIRECTIONS.values() if d != way], 3)

    unsafe = [s for s in SQUARES if s != p.king and p.danger(s)]
    near = [s for s in unsafe if s in reach('king', p.king, ())]
    far = [s for s in unsafe if s not in near
           and max(abs(s[0] - p.king[0]), abs(s[1] - p.king[1])) == 2]
    rng.shuffle(near)
    rng.shuffle(far)

    if mover == 'knight':
        idle = king
        opened = 'the knight was never on that line', 'line'
        stepped = 'the king has not moved', 'record'
    else:
        idle = knight
        opened = 'the knight has not moved', 'record'
        stepped = '{} was safe until Black moved'.format(king), 'line'
    still = 'it has not moved', 'record'

    piece = 'The piece on {}'.format
    moved = 'The piece on {} moved to {}'.format
    return [
        Quest('When-What', 'What happened just before the king was attacked?', moved(start, end), {
            moved(end, start): ('that is the move in reverse', 'direction'),
            moved(first_from, first_to): ('that was turn 1, one turn earlier', 'order'),
            moved(first_to, first_from): ('that is turn 1 in reverse', 'direction')}),
        Quest('When-Who', 'Which piece acted first, on turn 1?', piece(first_to), {
            piece(end): ('it acted on turn 2', 'order'),
            piece(idle): still,
            piece(name(p.black_king)): still}),
        Quest('Why-When', 'Why is the king attacked now, and not before?',
              piece(end) + ' gained a line to ' + king, {
                  piece(knight) + ' opened a line to ' + king: opened,
                  piece(king) + ' stepped into danger': stepped,
                  piece(start) + ' already attacked ' + king:
                      ('nothing attacked it at the end of turn 1', 'order')}),
        Quest('Why-Who', 'Whose motive explains the attack?', "Black's: to attack White's king", {
            "White's: to attack Black's king": ('White did not make the attacking move', 'side'),
            "White's: to defend Black's king": ('White did not make the attacking move', 'side'),
            "Black's: to defend White's king": ('the move attacks that king', 'purpose')}),
        Quest('Goal', 'What result does White need?', piece(king) + ' reaches safety', {
            piece(end) + ' retreats to ' + start: ("White can't make Black's moves", 'side'),
            piece(knight) + ' stays in place': ('the king would still be attacked', 'purpose'),
            piece(king) + ' stays in place': ('the king would still be attacked', 'purpose')}),
        Quest('Plan', 'Which square is safe for the king?', target,
              {name(s): p.danger(s) for s in (near + far)[:3]}),
        Quest('Execute', 'Which way does the king move from {} to {}?'.format(king, target),
              '1 ' + way,
              {'1 ' + d: ('that does not lead to ' + target, 'direction') for d in others}),
        _how_quest(kind, target, way, others[0], rng),
    ]


def _how_quest(kind, target, way, other, rng):
    """Vary two parts of the ruling, so every option shares equally with the rest."""
    truth = {'number': 1, 'direction': way, 'purpose': 'escape'}
    false = {'number': (2, 'wrong number: a king moves 1'),
             'direction': (other, 'wrong direction'),
             'purpose': ('attack', 'wrong reason: the goal was safety')}

    def ruling(*changed):
        part = dict(truth, **{trait: false[trait][0] for trait in changed})
        return "Move the king {} by {} to {}, to {} Black's {}".format(
            part['direction'], part['number'], target, part['purpose'], kind)

    one, two = rng.sample(sorted(truth), 2)
    return Quest('How', 'Which ruling joins the whole circuit?', ruling(), {
        ruling(one): (false[one][1], one),
        ruling(two): (false[two][1], two),
        ruling(one, two): (false[one][1], one)})


def write_gene(trait, first, second):
    return ''.join(trait[0].upper() if trait in strand else trait[0]
                   for strand in (first, second))


def write_genotype(first, second):
    """Two strands as genes, with = joining the pairs that are bonded."""
    return '  '.join(
        ('=' if set(traits) <= first | second else '-').join(
            write_gene(t, first, second) for t in traits)
        for traits in PAIRS.values())


class Purse:
    """Ores, trait coins, levels, genes, mood coins and leaves, kept in a file.

    Every change reads the file, changes it and writes it back, so the game, the Mood Furnace
    and the Word Garden can all be open at once.
    """

    def __init__(self, path):
        self.path = Path(path)
        self.ores, self.coins, self.levels = Counter(), Counter(), Counter()
        self.moods = Counter()  # mood coins by emotion
        self.crafts = Counter()     # blobs and lithium
        self.garden = set()     # leaves grown in word_garden.py
        self.sunk = Counter()   # how far each missed cell or word class has sunk
        self.genes = {}     # trait: recent results, such as '1101'
        self.used = set()   # traits and pairs that have removed options this round
        self.load()

    def load(self):
        if not self.path.exists():
            return
        for store in (self.ores, self.coins, self.levels, self.moods, self.crafts, self.sunk,
                      self.genes, self.garden):
            store.clear()
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            data.setdefault('levels', {})   # purses saved before levels existed
            data.setdefault('moods', {})    # or before mood coins
            data.setdefault('crafts', {})   # or before blobs
            data.setdefault('sunk', {})     # or before the crane
            for kind, names, store in (('ores', METALS, self.ores), ('coins', TRAITS, self.coins),
                                       ('levels', TRAITS, self.levels),
                                       ('moods', EMOTIONS, self.moods),
                                       ('crafts', CRAFTS, self.crafts),
                                       ('sunk', LIFTABLE, self.sunk)):
                for key, count in data[kind].items():
                    if key not in names or type(count) is not int or count < 0:
                        raise ValueError(key)
                    if kind == 'levels' and count >= len(LEVELS):
                        raise ValueError(key)
                    if kind == 'sunk' and count > DEEPEST:
                        raise ValueError(key)
                    store[key] = count
            for trait, results in data.get('genes', {}).items():
                if trait not in TRAITS or set(results) - set('01') or len(results) > CHANCES:
                    raise ValueError(trait)
                self.genes[trait] = str(results)
            leaves = data.get('garden', [])
            if type(leaves) is not list or not all(type(leaf) is str for leaf in leaves):
                raise ValueError('garden')
            self.garden.update(leaves)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            # Stop rather than overwrite a file that may not be ours.
            raise SystemExit('{} is not a readable purse. Move it, or choose another '
                             'file with --purse.'.format(self.path))

    def write(self):
        data = {'ores': dict(+self.ores), 'coins': dict(+self.coins),
                'levels': dict(+self.levels), 'moods': dict(+self.moods),
                'crafts': dict(+self.crafts), 'sunk': dict(+self.sunk), 'genes': self.genes,
                'garden': sorted(self.garden)}
        draft = self.path.with_name(self.path.name + '.tmp')
        draft.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
        os.replace(draft, self.path)

    def earn(self, cell):
        self.load()
        self.ores.update(ORES[cell])
        self.write()
        return ' + '.join('1 ' + ore for ore in ORES[cell])

    def gain(self, metal):
        """Add 1 ore from another game."""
        self.load()
        self.ores[metal] += 1
        self.write()

    def burn(self):
        """Use up 1 lithium. Return False if there is none."""
        self.load()
        if not self.crafts['lithium']:
            return False
        self.crafts['lithium'] -= 1
        self.write()
        return True

    def sink(self, name):
        """Lower a missed name in LIFTABLE by one level."""
        self.load()
        self.sunk[name] = min(DEEPEST, self.sunk[name] + 1)
        self.write()

    def settle(self, name, right):
        """After a platelet, let the crane raise a name one level if the answer was right."""
        self.load()
        before = self.sunk[name]
        if not right:
            print('  The crane leaves {} at {}.'.format(name, depth(before)))
            return
        self.sunk[name] = max(0, before - 1)
        self.write()
        print('  The crane lifts {} from {} to {}.'.format(
            name, depth(before), depth(self.sunk[name])))

    def lowest(self, names):
        """The name that has sunk furthest, or None if they are all level."""
        return max((n for n in names if self.sunk[n]), key=lambda n: self.sunk[n], default=None)

    def feel(self, emotion):
        """Add a mood coin."""
        self.load()
        self.moods[emotion] += 1
        self.write()

    def learned(self, trait):
        return self.genes.get(trait, '').count('1') >= HITS

    def carried(self):
        """The traits this player carries, as a mind that can be tested or evolved."""
        return frozenset(t for t in TRAITS if self.learned(t) or self.levels[t])

    def strands(self):
        """The learned strand and the crafted strand, each as a set of capital genes."""
        return (frozenset(t for t in TRAITS if self.learned(t)),
                frozenset(t for t in TRAITS if self.levels[t]))

    def gene(self, trait):
        return write_gene(trait, *self.strands())

    def bonded(self, pair):
        return set(PAIRS[pair]) <= self.carried()

    def genotype(self):
        return write_genotype(*self.strands())

    def record(self, quest, removed, chosen=None):
        """Note what a first answer shows. Options removed by a coin or level don't count."""
        if chosen:
            tested, result = {quest.wrong[chosen][1]}, '0'
        else:
            tested = {trait for o, (_, trait) in quest.wrong.items() if o not in removed}
            result = '1'
        self.load()
        changes = []
        for trait in sorted(tested):
            before = self.learned(trait)
            self.genes[trait] = (self.genes.get(trait, '') + result)[-CHANCES:]
            if self.learned(trait) != before:
                changes.append('  Gene {}: {}. You are now {}'.format(
                    'lost' if before else 'learned', trait, self.genotype()))
        self.write()
        return changes

    def smelt(self, trait):
        self.load()
        recipe = RECIPES[trait]
        short = ['{} {}'.format(n - self.ores[ore], ore)
                 for ore, n in recipe.items() if self.ores[ore] < n]
        if short:
            return 'Not enough ore for a {} coin: you need {} more.'.format(
                trait, ' and '.join(short))
        self.ores.subtract(recipe)
        self.coins[trait] += 1
        self.write()
        return 'Smelted 1 {} coin. It can {}.'.format(trait, TRAITS[trait])

    def craft(self, trait):
        self.load()
        level = self.levels[trait] + 1
        if level == len(LEVELS):
            return '{} is already at the top level.'.format(trait)
        if self.coins[trait] < level:
            return 'Level {} needs {} {} coin{}: you have {}.'.format(
                level, level, trait, '' if level == 1 else 's', self.coins[trait])
        self.coins[trait] -= level
        self.levels[trait] = level
        self.write()
        return '{} is now level {}: {}.'.format(trait, level, LEVELS[level])

    def spend(self, trait):
        self.load()
        self.coins[trait] = max(0, self.coins[trait] - 1)
        self.write()

    def ready(self):
        return [t for t, recipe in RECIPES.items()
                if all(self.ores[ore] >= n for ore, n in recipe.items())]

    def show(self):
        lines = ['  Ores:  ' + ', '.join('{} {}'.format(self.ores[m], m) for m in METALS)]
        for trait, recipe in RECIPES.items():
            cost = ' + '.join('{} {}'.format(n, ore) for ore, n in recipe.items())
            lines.append('  {:<10}level {}  {} coin{}  {:<24}{}'.format(
                trait, self.levels[trait], self.coins[trait],
                ' ' if self.coins[trait] == 1 else 's', cost,
                '<- ready to smelt' if trait in self.ready() else '').rstrip())
        if +self.moods:
            lines.append('  Moods: ' + ', '.join(
                '{} {}'.format(self.moods[e], e) for e in EMOTIONS if self.moods[e]))
        if +self.crafts:
            lines.append('  Crafts: ' + ', '.join(
                '{} {}'.format(self.crafts[c], c) for c in CRAFTS if self.crafts[c]))
        if +self.sunk:
            lines.append('  To lift: ' + ', '.join(
                '{} {}'.format(n, depth(self.sunk[n])) for n in LIFTABLE if self.sunk[n]))
        if self.garden:
            lines.append('  Garden: ' + count_leaves(self.garden))
        return '\n'.join(lines)


def depth(levels):
    return '{} down'.format(levels) if levels else 'level'


def show_crane(purse, names):
    """Print which names are level and which have sunk, lowest last."""
    print('\nTHE CRANE')
    for levels in range(DEEPEST + 1):
        here = [n for n in names if purse.sunk[n] == levels]
        if here:
            hook = '  <- lift next' if purse.lowest(names) in here else ''
            print('  {:<8}{}{}'.format(depth(levels), ', '.join(here), hook))


def count_leaves(garden):
    return '{} {}'.format(len(garden), 'leaf' if len(garden) == 1 else 'leaves')


def command(text, quest, options, removed, purse):
    """Run a purse command typed during a quest. Return True if text was one."""
    verb, _, trait = text.partition(' ')
    trait = trait.strip()
    purse.load()    # another program may have changed it
    if text == 'purse':
        print(purse.show())
        return True
    if text == 'self':
        print('  Your genotype: ' + purse.genotype())
        return True
    if verb not in ('smelt', 'spend', 'craft', 'use'):
        return False
    if verb == 'use' and trait in PAIRS:
        use_pair(trait, quest, options, removed, purse)
    elif trait not in TRAITS:
        print('  Choose a trait: ' + ', '.join(TRAITS))
    elif verb == 'smelt':
        print('  ' + purse.smelt(trait))
    elif verb == 'craft':
        print('  ' + purse.craft(trait))
    elif verb == 'spend' and not purse.coins[trait]:
        print('  You have no {} coin.'.format(trait))
    elif verb == 'use' and not purse.levels[trait]:
        print('  {} has no level yet. Craft 1 {} coin to reach level 1.'.format(trait, trait))
    else:
        level = purse.levels[trait]
        seen = [o for o in options if o in quest.wrong and o not in removed
                and quest.wrong[o][1] == trait]
        if verb == 'use' and (level == 1 or not seen):
            print('  {} sees {} wrong option{} here.'.format(
                trait, len(seen), '' if len(seen) == 1 else 's'))
            return True
        if not seen:
            print('  A {} coin sees nothing here, so you keep it.'.format(trait))
            return True
        if verb == 'spend':
            purse.spend(trait)
        elif trait in purse.used:
            print('  {} has already removed options this round.'.format(trait))
            return True
        else:
            purse.used.add(trait)
            seen = seen[:1] if level == 2 else seen
        for option in seen:
            removed.add(option)
            print('  {} removes {}: {}'.format(
                trait, 'abcd'[options.index(option)], quest.wrong[option][0]))
    return True


def use_pair(pair, quest, options, removed, purse):
    """Once per round, a bonded pair removes one wrong option either trait can see."""
    seen = [o for o in options if o in quest.wrong and o not in removed
            and quest.wrong[o][1] in PAIRS[pair]]
    if not purse.bonded(pair):
        missing = [t for t in PAIRS[pair] if t not in purse.carried()]
        print('  {} is not bonded yet. You still need: {}.'.format(pair, ', '.join(missing)))
    elif pair in purse.used:
        print('  {} has already removed an option this round.'.format(pair))
    elif not seen:
        print('  {} sees nothing here, so you keep it.'.format(pair))
    else:
        purse.used.add(pair)
        removed.add(seen[0])
        print('  {} removes {}: {}'.format(
            pair, 'abcd'[options.index(seen[0])], quest.wrong[seen[0]][0]))


def ask(quest, rng, auto=False, purse=None, ore=True):
    """Repeat a quest until it is solved. Return True if the first answer was right."""
    options = [quest.right] + list(quest.wrong)
    rng.shuffle(options)
    print('\n[{}] {}'.format(quest.cell, quest.question))
    for letter, option in zip('abcd', options):
        print('  {}) {}'.format(letter, option))
    if auto:
        for letter, option in zip('abcd', options):
            if option in quest.wrong:
                print('     rule out {}: {}'.format(letter, quest.wrong[option][0]))
        print('  => {}) {}'.format('abcd'[options.index(quest.right)], quest.right))
        return True
    first = True
    removed = set()
    while True:
        answer = ' '.join(input('  Your answer (a-d, purse, q to quit): ').lower().split())
        if answer == 'q':
            raise EOFError
        if purse and command(answer, quest, options, removed, purse):
            continue
        if len(answer) != 1 or answer not in 'abcd':
            print('  Please type a, b, c or d.')
            continue
        choice = options['abcd'.index(answer)]
        if choice == quest.right:
            earned = purse.earn(quest.cell) if purse and first and ore else ''
            print('  Correct.' + (' You collect ' + earned + '.' if earned else ''))
            if purse and first:
                for change in purse.record(quest, removed):
                    print(change)
            return first
        if choice in removed:
            print('  That option has been ruled out.')
            continue
        print('  Not that one: {}. Try again.'.format(quest.wrong[choice][0]))
        if purse and first:
            for change in purse.record(quest, removed, choice):
                print(change)
        first = False


def play(rng, rounds, auto, purse=None, blocks=None):
    """Play linked rounds. After each one, a platelet works on the cell that has sunk furthest."""
    asked = set()   # only cells that this kind of round can ask about
    p = None
    quests = block_quests if blocks else make_quests

    def board(rng):
        return block_board(rng, blocks) if blocks else Position(rng)

    try:
        for number in range(1, rounds + 1):
            linked = p.follow(rng) if p and not blocks else None
            if p and not linked and not blocks:
                print('\nBlack has no new attack that fits, so a new board begins.')
            p = linked or board(rng)
            if purse:
                purse.used.clear()
            show(p, 'Quest {}{}'.format(number, ' (continued)' if linked else ''))
            for quest in quests(p, rng):
                asked.add(quest.cell)
                if not ask(quest, rng, auto, purse):
                    purse.sink(quest.cell)
            if blocks:
                reflect(p.behavior, rng, auto)
            else:
                print('\nQuest solved: the king is safe on {}.'.format(name(p.target)))
            if purse:
                cell = purse.lowest(c for c in ORES if c in asked)
                if cell:
                    platelet(cell, board, quests, rng, purse)
                print('\n' + purse.show())
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')
    if purse and purse.lowest(ORES):
        print('Practice next: {}. Type: python cube_quest.py --crane'.format(purse.lowest(ORES)))


def platelet(cell, board, quests, rng, purse):
    """One extra quest on a cell. A right first answer lets the crane lift it one level."""
    quest = None
    while not quest:    # not every blocking board tests every cell
        p = board(rng)
        quest = next((q for q in quests(p, rng) if q.cell == cell), None)
    show(p, 'Platelet quest: lifting {}'.format(cell))
    purse.settle(cell, ask(quest, rng, purse=purse))


def lift_cell(cell, rng, purse):
    purse.used.clear()
    if cell in BLOCK_CELLS:
        platelet(cell, block_board, block_quests, rng, purse)
    else:
        platelet(cell, Position, make_quests, rng, purse)


def run_crane(purse, names, platelet_for):
    """Play platelets, lowest name first, until every one is level."""
    try:
        while purse.lowest(names):
            show_crane(purse, names)
            platelet_for(purse.lowest(names))
            purse.load()
        show_crane(purse, names)
        print('\nEverything is level, so there is nothing to lift.')
    except (EOFError, KeyboardInterrupt):
        print('\nStopped. The crane remembers where you got to.')


def show(p, title):
    print('\n=== {} ===\n{}'.format(title, p.draw()))
    turns = p.story()
    for number, move in enumerate(turns, 1):
        print('  Turn {}: {}'.format(number, move))
    print('  Turn {}: White to move. The king on {} is {}.'.format(
        len(turns) + 1, name(p.king), 'attacked' if p.attacked else 'not attacked yet'))


def think(mind, quest, rng):
    """One answer from a mind: a habit if it has one, otherwise its checks, then a guess."""
    options = [quest.right] + list(quest.wrong)
    rng.shuffle(options)
    if 'first' in mind:
        return options[0]
    if 'longest' in mind:
        return max(options, key=len)
    return rng.choice([o for o in options
                       if o == quest.right or quest.wrong[o][1] not in mind])


def exam(mind, quests, rng):
    """Share of quests a mind answers correctly."""
    return sum(think(mind, q, rng) == q.right for q in quests) / len(quests)


def new_quests(rng, boards):
    return [q for _ in range(boards) for q in make_quests(Position(rng), rng)]


def odds(mind, quests):
    """Average chance that a mind without habits solves each quest."""
    chances = [1 / (1 + sum(trait not in mind for _, trait in q.wrong.values())) for q in quests]
    return sum(chances) / len(chances)


def phenotype(mind, quests):
    """The odds that a mind solves each cell."""
    cells = {}
    for quest in quests:
        cells.setdefault(quest.cell, []).append(quest)
    return {cell: odds(mind, group) for cell, group in cells.items()}


def show_self(purse, rng):
    """Print the player's chromosomes, genes and phenotype."""
    mind = purse.carried()
    print('Your genotype: ' + purse.genotype())

    print('\nCHROMOSOMES     learned  crafted')
    for number, (pair, traits) in enumerate(PAIRS.items(), 1):
        genes = [purse.gene(t) for t in traits]
        print('  {} {:<12}{:<9}{:<9}{}'.format(
            number, pair, ' '.join(g[0] for g in genes), ' '.join(g[1] for g in genes),
            'bonded' if purse.bonded(pair) else 'not bonded'))

    print('\nGENES')
    for trait in TRAITS:
        results = purse.genes.get(trait, '')
        how = [word for word, has in (('learned', purse.learned(trait)),
                                      ('crafted', purse.levels[trait])) if has]
        print('  {}  {:<11}{:<19}{} right of last {}'.format(
            purse.gene(trait), trait, ' + '.join(how) or 'not carried',
            results.count('1'), len(results)))

    print('\nPHENOTYPE')
    print('  Traits that show: ' + (', '.join(t for t in TRAITS if t in mind) or 'none yet'))
    quests = new_quests(rng, 200)
    print('  Odds for a mind with only these traits, over {} new quests (guessing is 25%):'.format(
        len(quests)))
    for cell, score in phenotype(mind, quests).items():
        print('    {:<11}{:>4.0%}  {}'.format(cell, score, '#' * round(score * 20)))
    print('    {:<11}{:>4.0%}'.format('Overall', odds(mind, quests)))
    missing = [t for t in TRAITS if t not in mind]
    if missing:
        best = next_gene(mind, missing)
        print('\nThe gene that would help most next: {} ({}).'.format(best, TRAITS[best]))
    else:
        print('\nYou carry every trait, so every pair is bonded.')


def show_distribution(purse):
    """Print each kind of item in the purse, most first, with its share of that kind."""
    print('PURSE DISTRIBUTION')
    for kind, names, store in (('Ores', METALS, purse.ores), ('Trait coins', TRAITS, purse.coins),
                               ('Trait levels', TRAITS, purse.levels),
                               ('Mood coins', EMOTIONS, purse.moods),
                               ('Crafts', CRAFTS, purse.crafts)):
        total = sum(store.values())
        print('\n{}: {}'.format(kind, total or 'none yet'))
        for item in sorted(names, key=lambda n: -store[n]):
            if store[item]:
                share = store[item] / total
                print('  {:<11}{:>5}{:>6.0%}  {}'.format(
                    item, store[item], share, '#' * round(share * 20)))
        missing = [n for n in names if not store[n]]
        if total and missing:
            print('  None of: ' + ', '.join(missing))
    if purse.garden:
        print('\nGarden: ' + count_leaves(purse.garden))


def next_gene(mind, choices):
    """The trait that would raise a mind's odds most. The same mind always gets the same answer."""
    quests = new_quests(random.Random(0), 200)
    return max(choices, key=lambda t: odds(mind | {t}, quests))


def practise(purse, trait, rng):
    """Ask quests that test one trait until its gene is learned. Practice earns no ore."""
    if trait == 'next':
        choices = [t for t in TRAITS if not purse.learned(t)]
        if not choices:
            print('You have learned every gene.')
            return
        trait = next_gene(purse.carried(), choices)
    if purse.learned(trait):
        print('You have already learned {}: {}'.format(trait, purse.genotype()))
        return
    print('Learning {}: {}.'.format(trait, TRAITS[trait]))
    print('You need {} right of your last {}. Practice earns no ore.'.format(HITS, CHANCES))
    number = 0
    try:
        while not purse.learned(trait):
            p = Position(rng)
            fits = [q for q in make_quests(p, rng)
                    if trait in {seen for _, seen in q.wrong.values()}]
            if not fits:
                continue
            number += 1
            show(p, 'Practice {}: {}'.format(number, trait))
            ask(rng.choice(fits), rng, purse=purse, ore=False)
            results = purse.genes.get(trait, '')
            print('  {}: {} right of last {}'.format(trait, results.count('1'), len(results)))
    except (EOFError, KeyboardInterrupt):
        print('\nStopped. Your progress is saved.')


def alter(purse, names, rng):
    """Flip genes in a copy of the player's traits and compare the odds. Saves nothing."""
    before = purse.carried()
    flips = {t for n in names for t in PAIRS.get(n, (n,))}
    after = before ^ flips
    print('Your genotype: {}\n'.format(purse.genotype()))
    for trait in TRAITS:
        if trait in flips:
            print('  {}: {}'.format(trait, 'switched off' if trait in before else 'switched on'))
    quests = new_quests(rng, 200)
    old, new = phenotype(before, quests), phenotype(after, quests)
    old['Overall'], new['Overall'] = odds(before, quests), odds(after, quests)
    print('\n  {:<11}{:>6}{:>8}'.format('Odds', 'now', 'altered'))
    for cell in old:
        change = round(100 * new[cell]) - round(100 * old[cell])
        print('  {:<11}{:>6.0%}{:>8.0%}  {}'.format(
            cell, old[cell], new[cell], '{:+d}'.format(change) if change else ''))
    print('\nThis is only a test: your saved genes have not changed.')


def compass(purse):
    """Show the four steps of growth as compass points, and point to the next one."""
    mind = purse.carried()
    quests = new_quests(random.Random(0), 200)
    now = odds(mind, quests)
    missing = [t for t in TRAITS if t not in mind]
    if missing:
        gene = next_gene(mind, missing)
        results = purse.genes.get(gene, '')
        east = '{} would take you to {:.0%}'.format(gene, odds(mind | {gene}, quests))
        south = '{}: {} right of last {}'.format(gene, results.count('1'), len(results))
        # Test a gene before starting on it; once started, keep earning it.
        point = 'S' if results else 'E'
    else:
        gene, east, south, point = 'history', 'nothing left to add', 'every gene carried', 'W'
    steps = {'N': ('SEE', 'you carry {} of {} genes: {:.0%}'.format(len(mind), len(TRAITS), now),
                   '--self'),
             'E': ('TEST', east, '--alter ' + gene),
             'S': ('EARN', south, '--learn ' + gene if missing else '--learn'),
             'W': ('CHECK', '{} of {} pairs bonded'.format(
                 sum(map(purse.bonded, PAIRS)), len(PAIRS)), '--self')}
    needle = {'E': 'o-->', 'S': 'o', 'W': '<--o'}[point]
    print("""
                N  see
                |
    W  check {:^7} E  test
                {}
                S  earn
""".format(needle, 'v' if point == 'S' else '|'))
    for key, (step, state, flag) in steps.items():
        print(' {} {}  {:<6}{:<36}{}'.format('>' if key == point else ' ', key, step, state, flag))
    print('\nNext: python cube_quest.py ' + steps[point][2])
    if point == 'E':
        print('Then: python cube_quest.py ' + steps['S'][2])


def cross(you, partner):
    """The four children of two parents, keyed by compass diagonal.

    Your strands lie north and south, your partner's east and west. Each child
    takes one strand from each parent.
    """
    north, south = you
    east, west = partner
    return {'NW': (north, west), 'NE': (north, east), 'SW': (south, west), 'SE': (south, east)}


def mixed_children(you, partner):
    """Every child possible when each chromosome is passed on separately."""
    children = set()
    for picks in itertools.product(range(2), repeat=2 * len(PAIRS)):
        child = []
        for parent, choice in ((you, picks[:len(PAIRS)]), (partner, picks[len(PAIRS):])):
            child.append(frozenset(t for traits, side in zip(PAIRS.values(), choice)
                                   for t in traits if t in parent[side]))
        children.add(tuple(child))
    return children


def show_cross(you, partner, partner_name):
    """Print a cross on the compass. Saves nothing."""
    quests = new_quests(random.Random(0), 200)
    known = {}

    def score(strands):
        mind = strands[0] | strands[1]
        if mind not in known:
            known[mind] = odds(mind, quests)
        return known[mind]

    children = cross(you, partner)
    label = {point: '{} {:.0%}'.format(point, score(child)) for point, child in children.items()}
    print("""
    {NW:>8}   N   {NE}
             \\  |  /
          W --  x  -- E
             /  |  \\
    {SW:>8}   S   {SE}
""".format(**label))
    print('PARENTS')
    for who, strands, points in (('you', you, 'N learned, S crafted'),
                                 (partner_name, partner, 'E and W')):
        print('  {}  {:>4.0%}  {} ({})'.format(
            write_genotype(*strands), score(strands), who, points))
    print('\nCHILDREN')
    for point, child in children.items():
        print('  {}  {:>4.0%}  {} ({} + {})'.format(
            write_genotype(*child), score(child), point, point[0], point[1]))
    mixed = mixed_children(you, partner)
    best = max(sorted(mixed, key=lambda c: write_genotype(*c)), key=score)
    print('\nBEST POSSIBLE CHILD, if each chromosome is passed on separately')
    print('  {}  {:>4.0%}'.format(write_genotype(*best), score(best)))
    print('\nThis is only a test: no purse has changed.')


def evolve(rng, generations, ancestor=None, size=12, keep=4, boards=10):
    """Minds splinter by gaining or losing one trait, and the best solvers survive."""
    genes = list(TRAITS) + list(HABITS)

    if ancestor is None:
        minds = [frozenset(rng.sample(genes, 2)) for _ in range(size)]
        print('Each mind starts with 2 random traits.', end=' ')
    else:
        minds = [ancestor] + [ancestor ^ {rng.choice(genes)} for _ in range(size - 1)]
        print('Every mind descends from you, with one trait changed.', end=' ')
    first = minds[0]
    print('The best {} of {} survive.\n'.format(keep, size))
    for generation in range(1, generations + 1):
        quests = new_quests(rng, boards)
        scored = sorted(((exam(m, quests, rng), i, m) for i, m in enumerate(minds)),
                        key=lambda entry: (-entry[0], entry[1]))
        score, _, best = scored[0]
        if generation == 1:
            first = best
        print('Generation {:>2}  {:>4.0%}  {}'.format(
            generation, score, ' '.join(g for g in genes if g in best) or '(none)'))
        parents = [m for _, _, m in scored[:keep]]
        # A splinter copies a survivor and flips one trait.
        minds = parents + [rng.choice(parents) ^ {rng.choice(genes)}
                           for _ in range(size - keep)]

    quests = new_quests(rng, 100)
    print('\nFinal exam: {} new quests'.format(len(quests)))
    you = [] if ancestor is None else [('Your genotype', ancestor)]
    for label, mind in [('Pure guessing', frozenset())] + you + [
                        ('Best of generation 1', first),
                        ('Best of generation {}'.format(generations), best)]:
        print('  {:<24}{:>4.0%}'.format(label, exam(mind, quests, rng)))
    print('\nTraits that survived:')
    for gene in genes:
        if gene in best:
            print('  {:<10}{}'.format(gene, TRAITS.get(gene) or HABITS[gene]))
    return best


def positive(text):
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError('must be 1 or more')
    return number


def main():
    parser = argparse.ArgumentParser(description='A circuit of self-generated quests.')
    parser.add_argument('--auto', action='store_true', help='let the circuit solve itself')
    parser.add_argument('--rounds', type=positive, default=1, help='linked rounds (default 1)')
    parser.add_argument('--blocks', nargs='?', const='any', choices=['any'] + sorted(BEHAVIORS),
                        metavar='BEHAVIOR', help='rounds about ways to face an attack '
                                                 '(default: any of the five)')
    parser.add_argument('--self', action='store_true', dest='own',
                        help='show your chromosomes, genes and phenotype, '
                             'or evolve from them with --evolve')
    parser.add_argument('--distribution', action='store_true',
                        help='show what your purse holds, and the share of each item')
    parser.add_argument('--crane', action='store_true',
                        help='lift the questions you have missed, lowest first')
    parser.add_argument('--compass', action='store_true', help='show your next step')
    parser.add_argument('--cross', nargs='?', const='', metavar='PURSE',
                        help='breed with another purse file (default: a random partner)')
    parser.add_argument('--learn', nargs='?', const='next', choices=['next'] + list(TRAITS),
                        metavar='TRAIT', help='practise one gene (default: the most useful)')
    parser.add_argument('--alter', nargs='+', choices=list(TRAITS) + list(PAIRS),
                        metavar='TRAIT', help='test flipping traits or pairs, without saving')
    parser.add_argument('--evolve', type=positive, nargs='?', const=25, metavar='GENERATIONS',
                        help='evolve minds that solve quests (default 25 generations)')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that keeps your ores, coins, levels and genes '
                             '(default %(default)s)')
    parser.add_argument('--seed', type=int, help='repeat a particular run')
    args = parser.parse_args()
    rng = random.Random(args.seed)
    if args.distribution:
        show_distribution(Purse(args.purse))
    elif args.crane:
        purse = Purse(args.purse)
        run_crane(purse, ORES, lambda cell: lift_cell(cell, rng, purse))
    elif args.compass:
        compass(Purse(args.purse))
    elif args.cross is not None:
        if args.cross and not Path(args.cross).exists():
            parser.error('no purse file at ' + args.cross)
        partner = Purse(args.cross).strands() if args.cross else tuple(
            frozenset(t for t in TRAITS if rng.random() < 0.5) for _ in range(2))
        show_cross(Purse(args.purse).strands(), partner,
                   'partner' if args.cross else 'random partner')
    elif args.learn:
        practise(Purse(args.purse), args.learn, rng)
    elif args.alter:
        alter(Purse(args.purse), args.alter, rng)
    elif args.evolve:
        evolve(rng, args.evolve, Purse(args.purse).carried() if args.own else None)
    elif args.own:
        show_self(Purse(args.purse), rng)
    else:
        play(rng, args.rounds, args.auto, None if args.auto else Purse(args.purse), args.blocks)


if __name__ == '__main__':
    main()
