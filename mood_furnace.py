"""Mood Furnace: smelt elements into a mood, an emotion and a mood coin.

Create three elements. Each is worth 10, and at 30 the furnace fires. The signal
then runs through parts that are wired together, each fed by the ones before it:

    FUNCTION > ACTION > TRIGGER > RELAYS > CHIPS > COIN

One relay weighs the mix and the other looks for elements from the same row of the
periodic table. Together they set the mood:

                two or more share a row    every row is different
    light       bright                     tense
    heavy       steady                     low

You can also travel to an emotion you choose. Each step has three stages:

    option      a path     open: nothing has happened yet
    choice      a trail    made, but you can still go back
    decision    a road     the furnace has fired, so it is final

    python mood_furnace.py                      create elements and collect coins
    python mood_furnace.py carbon oxygen iron   smelt these three
    python mood_furnace.py --road calm          travel to calm, choosing from three paths
    python mood_furnace.py --road               travel to an emotion you have not found
    python mood_furnace.py --timer              let the clock fill a set in 30 minutes
    python mood_furnace.py --timer 30           run the clock for 30 seconds, or one coin
    python mood_furnace.py --lithium            burn 1 lithium to fill a set in 15 minutes
    python mood_furnace.py --auto               watch a random mix (the coin is not kept)
    python mood_furnace.py --road --auto        watch the furnace find its own way
    python mood_furnace.py --craft              turn full sets of coins into blobs
    python mood_furnace.py --moods              show the mood coins you have
    python mood_furnace.py --year               share this year out among all 118 elements
    python mood_furnace.py --circuit            show how the parts are wired

Coins are kept in the same purse as your Cube Quest coins. Every element adds 10
toward a full set of 1800: five coins of each of the twelve emotions, at 30 a coin.
A full set crafts into a blob, and 8 blobs set into lithium: 1440 elements in all.
On the timer one point is one second. Its smallest part is a bite, which is one atto,
or .000000000000000001. A bite is a bit, and 8 bites are a chew, which is a byte.
Lithium runs the timer at double speed, two points a second, for one full set.
The moods are rules of this game, not facts about the elements.
"""
import argparse
import calendar
import csv
import random
import shutil
import sys
import time
from collections import Counter, namedtuple
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from cube_quest import EMOTIONS, MOODS, PURSE_FILE, Purse
from operations import in_words, solve

WORTH, FULL = 10, 30    # what each element is worth, and what the furnace needs
SET = 5                 # coins of each emotion in a full set, which is worth 1800
BLOBS = 8               # blobs in one lithium
BITES, CHEW = 10 ** 18, 8    # bites in one point, and bites in a chew
DAY = 86400             # seconds, the longest the timer runs
BOOST = 2               # points a second on lithium
LOOK = 20               # elements to look through for three paths
LIMIT = 440             # grams; about half of all possible mixes are lighter
OTHER_SPELLINGS = {'aluminium': 'aluminum', 'caesium': 'cesium', 'sulphur': 'sulfur'}
MOOD_OF = {('light', 'matched'): 'bright', ('heavy', 'matched'): 'steady',
           ('light', 'mixed'): 'tense', ('heavy', 'mixed'): 'low'}

Element = namedtuple('Element', 'number symbol name row grams')

# takes lists the signals that feed a part. A part waits until all of them arrive,
# and its own signal has the part's name.
Part = namedtuple('Part', 'kind name takes job')
WIRES = (
    Part('FUNCTION', 'value', ('element',), 'gives the element its worth'),
    Part('ACTION', 'load', ('element', 'value'), 'puts it in the furnace'),
    Part('TRIGGER', 'full', ('load',), 'fires when the furnace is full'),
    Part('RELAY', 'weight', ('full',), 'switches to light or heavy'),
    Part('RELAY', 'rows', ('full',), 'switches to matched or mixed'),
    Part('CHIP', 'mood', ('weight', 'rows'), 'turns both relays into a mood'),
    Part('CHIP', 'emotion', ('full', 'mood'), "picks one of the mood's emotions"),
    Part('FURNACE', 'coin', ('mood', 'emotion'), 'mints the coin and empties the furnace'))


class Furnace:
    """Each method named in WIRES is a part. It returns (its signal or None, what happened)."""

    def __init__(self):
        self.mix, self.heat = [], 0

    def send(self, element):
        """Run an element through the wires. Returns (what happened, the coin's emotion or None)."""
        signals, lines = {'element': element}, []
        for part in WIRES:
            if all(wire in signals for wire in part.takes):
                signal, text = getattr(self, part.name)(*(signals[wire] for wire in part.takes))
                lines.append('  {:<10}{:<9}{}'.format(part.kind, part.name, text))
                if signal is not None:
                    signals[part.name] = signal
        return lines, signals.get('coin')

    def value(self, element):
        return WORTH, '{} is worth {}'.format(element.name, WORTH)

    def load(self, element, value):
        self.mix.append(element)
        self.heat += value
        return self.heat, '{} = {}'.format(' + '.join(e.symbol for e in self.mix), self.heat)

    def full(self, load):
        if load < FULL:
            return None, '{} of {}, so it waits'.format(load, FULL)
        return tuple(self.mix), '{} of {}, so it fires'.format(load, FULL)

    def weight(self, full):
        grams = sum(e.grams for e in full)
        light = grams < LIMIT
        return ('light' if light else 'heavy'), 'one unit of each is {} g, {} {} g: {}'.format(
            grams, 'under' if light else 'not under', LIMIT, 'light' if light else 'heavy')

    def rows(self, full):
        row, count = Counter(e.row for e in full).most_common(1)[0]
        if count == 1:
            return 'mixed', 'every row is different: mixed'
        return 'matched', '{} of {} are from row {}: matched'.format(count, len(full), row)

    def mood(self, weight, rows):
        mood = MOOD_OF[weight, rows]
        return mood, '{} and {} make {}'.format(weight, rows, mood)

    def emotion(self, full, mood):
        choices = MOODS[mood]
        total = sum(e.number for e in full)
        left = int(solve(total, '%', len(choices))[1])
        return choices[left], '{} = {}, and {} % {} = {}: {}'.format(
            ' + '.join(str(e.number) for e in full), total, total, len(choices), left,
            choices[left])

    def coin(self, mood, emotion):
        worth = self.heat
        self.mix, self.heat = [], 0
        return emotion, '1 {} coin ({} mood), worth {}'.format(emotion, mood, worth)


class Option:
    """A path: an element you could create next. Nothing has happened yet."""

    def __init__(self, trail, element):
        self.trail, self.element = trail, element
        self.mix = trail.mix + (element,)
        self.ahead = None

    def choose(self):
        """Take the path. The trail grows, or becomes a road when the furnace is full.
        Taking a path again leads to the same place."""
        if not self.ahead:
            full = len(self.mix) * WORTH >= FULL
            self.ahead = Decision(self.mix) if full else Choice(self.mix, self.trail)
        return self.ahead


class Choice:
    """A trail: the elements chosen so far. You can still go back along it."""

    def __init__(self, mix=(), before=None):
        self.mix, self.before = mix, before
        self.paths = []

    def options(self, goal, elements, rng):
        """Three paths, which stay the same if you come back. If the goal is still
        in reach, at least one path leads toward it."""
        if not self.paths:
            toward, away = [], []
            for looked, element in enumerate(rng.sample(elements, len(elements)), 1):
                path = Option(self, element)
                (toward if reaches(path.mix, goal, elements) else away).append(path)
                if toward and (len(away) > 1 or looked >= LOOK):
                    break
            self.paths = (toward[:1] + away + toward[1:])[:3]
            rng.shuffle(self.paths)
        return self.paths


class Decision:
    """A road: a full mix and the emotion it led to. It can't be undone."""

    def __init__(self, mix):
        self.mix = mix
        furnace = Furnace()
        for element in mix:
            self.lines, self.emotion = furnace.send(element)


def outcome(mix):
    """The emotion a full mix makes."""
    parts = Furnace()
    mood, _ = parts.mood(parts.weight(mix)[0], parts.rows(mix)[0])
    return parts.emotion(mix, mood)[0]


def reaches(mix, goal, elements):
    """Whether a mix makes the goal, or still can once it is full."""
    if len(mix) * WORTH >= FULL:
        return outcome(mix) == goal
    return any(reaches(mix + (e,), goal, elements) for e in elements)


def load_elements():
    with open(Path(__file__).with_name('elements.csv'), encoding='utf-8', newline='') as f:
        return [Element(int(row['number']), row['symbol'], row['name'], int(row['period']),
                        Decimal(row['grams_per_unit'])) for row in csv.DictReader(f)]


def find(text, elements):
    """The element with this name, symbol or number, or None."""
    text = text.strip().lower()
    text = OTHER_SPELLINGS.get(text, text)
    return next((e for e in elements
                 if text in (e.name.lower(), e.symbol.lower(), str(e.number))), None)


def show_circuit():
    print('Each part waits for the signals it takes.\n')
    for part in WIRES:
        print('  {:<10}{:<9}takes {:<17}{}'.format(
            part.kind, part.name, ' + '.join(part.takes), part.job))


def progress(purse, heat=0):
    """How much of a full set is done. Coins past SET of one emotion don't count."""
    kept = sum(min(purse.moods[e], SET) for e in EMOTIONS)
    return '{}/{}'.format(kept * FULL + heat, len(EMOTIONS) * SET * FULL)


def full_set(purse):
    text = 'Full set: {}.'.format(progress(purse))
    return text + ' Use --craft to make a blob.' if whole_sets(purse) else text


def whole_sets(purse):
    return min(purse.moods[e] for e in EMOTIONS) // SET


def craft(purse):
    """Turn every full set into a blob, and every BLOBS blobs into lithium. Other coins stay."""
    purse.load()    # a timer may have added coins
    blobs = whole_sets(purse)
    if not blobs:
        print('A blob takes {} coins of each emotion. You still need: {}.'.format(SET, ', '.join(
            '{} {}'.format(SET - purse.moods[e], e) for e in EMOTIONS if purse.moods[e] < SET)))
        return
    for emotion in EMOTIONS:
        purse.moods[emotion] -= blobs * SET
    lithium, purse.crafts['blob'] = divmod(purse.crafts['blob'] + blobs, BLOBS)
    purse.crafts['lithium'] += lithium
    purse.write()
    print('Full sets crafted into blobs: {} (coins used: {}).'.format(
        blobs, blobs * SET * len(EMOTIONS)))
    if lithium:
        print('{} blobs set into {} lithium.'.format(lithium * BLOBS, lithium))
    show_crafts(purse)


def show_crafts(purse):
    print('  Blobs: {}/{}. Lithium: {}.'.format(
        purse.crafts['blob'], BLOBS, purse.crafts['lithium']))


def show_moods(purse):
    print('\nMOOD COINS')
    for mood, emotions in MOODS.items():
        print('  {:<8}{}'.format(mood, ', '.join(
            '{} {}'.format(purse.moods[e], e) for e in emotions)))
    print('  Found {} of {} emotions.'.format(sum(purse.moods[e] > 0 for e in EMOTIONS),
                                              len(EMOTIONS)))
    print('  A set is {} coins of each emotion, each worth {}.'.format(SET, FULL))
    print('  ' + full_set(purse))
    show_crafts(purse)


def smelt(mix, purse=None):
    """Smelt a full mix, and keep the coin if there is a purse."""
    furnace = Furnace()
    for element in mix:
        lines, emotion = furnace.send(element)
        print('\n'.join(lines) + '\n')
    keep(emotion, purse)


def keep(emotion, purse):
    if purse:
        purse.feel(emotion)
        print('The {} coin is in your purse. {}'.format(emotion, full_set(purse)))
    else:
        print('This was a demonstration, so the coin was not kept.')


def show_goal(goal):
    mood = next(m for m, emotions in MOODS.items() if goal in emotions)
    weight, rows = next(relays for relays, m in MOOD_OF.items() if m == mood)
    print('GOAL  {}, from the {} mood'.format(goal, mood))
    print('  The mix must be {}: {} {} g for one unit of each element.'.format(
        weight, 'under' if weight == 'light' else 'at least', LIMIT))
    print('  It must be {}: {}.'.format(rows, 'two or more elements from the same row'
                                        if rows == 'matched' else 'every element from its own row'))
    print('  The element numbers must add up to a total that leaves {} when divided by {}.'.format(
        MOODS[mood].index(goal), len(MOODS[mood])))


def travel(goal, elements, rng, purse=None):
    """Choose paths until the trail becomes a road. Without a purse, find the way unaided."""
    show_goal(goal)
    trail, back = Choice(), 0
    while isinstance(trail, Choice):
        paths = trail.options(goal, elements, rng)
        print('\nOPTIONS  {} paths'.format(len(paths)))
        for letter, path in zip('abc', paths):
            e = path.element
            print('  {}) {:<14}number {:<5}row {}   {} g'.format(
                letter, e.name, e.number, e.row, e.grams))
        if purse:
            answer = read('CHOICE  a, b or c (back to undo, q to quit): ')
        else:
            answer = 'abc'[[reaches(p.mix, goal, elements) for p in paths].index(True)]
            print('CHOICE  ' + answer)
        if answer == 'back' and trail.before:
            trail, back = trail.before, back + 1
        elif answer == 'back':
            print('  This is the start of the trail.')
        elif answer in ('a', 'b', 'c'):
            trail = paths['abc'.index(answer)].choose()
        else:
            print('  Type a, b, c, back or q.')
        if isinstance(trail, Choice) and trail.mix:
            print('  Trail: ' + ' --> '.join([e.symbol for e in trail.mix] + ['?']))
    print('\nDECISION')
    print('\n'.join(trail.lines))
    print('  Road: ' + ' ==> '.join([e.symbol for e in trail.mix] + [trail.emotion]))
    if trail.emotion == goal:
        print('\nYou reached {}. Steps back: {}.'.format(goal, back) if purse else
              '\nThe furnace reached {}.'.format(goal))
    else:
        print('\nThat road led to {}, not {}.'.format(trail.emotion, goal))
    keep(trail.emotion, purse)


def find_way(goal, elements, rng):
    """A random mix that makes the goal."""
    mix = ()
    while len(mix) * WORTH < FULL:
        mix += (next(e for e in rng.sample(elements, len(elements))
                     if reaches(mix + (e,), goal, elements)),)
    return mix


def clock(seconds):
    return '{:02}:{:02}:{:02}'.format(seconds // 3600, seconds // 60 % 60, seconds % 60)


def bites(points, size=1, speed=1):
    """How many bites of time some points take, or how many pieces of size bites, in words."""
    return in_words(points * BITES // size // speed) or '0'


def run_lithium(elements, rng, purse):
    """Burn 1 lithium to run the timer at double speed for one full set."""
    if not purse.burn():
        print('You have no lithium. {} full sets of mood coins craft into 1.'.format(BLOBS))
        show_crafts(purse)
        return
    print('1 lithium burned. It lasts for one full set, and stopping early won\'t bring it back.')
    run_timer(len(EMOTIONS) * SET * FULL, elements, rng, purse, BOOST)


def run_timer(length, elements, rng, purse=None, speed=1):
    """Feed the furnace an element every WORTH points, aiming for the emotions with the fewest
    coins, so that a set fills evenly. The length is in points, at speed points a second."""
    print('{}: an element every {}, a coin every {}, a full set in {}.'.format(
        'One point is one second' if speed == 1 else '{} points a second'.format(speed),
        WORTH // speed, FULL // speed, clock(len(EMOTIONS) * SET * FULL // speed)))
    print('Running for {}. Press Ctrl+C to stop.\n'.format(clock(length // speed)), flush=True)
    furnace, made, mix, passed = Furnace(), Counter(), (), 0
    live = sys.stdout.isatty()
    start = time.monotonic()
    try:
        while passed < length:
            width = shutil.get_terminal_size().columns - 1
            if live:
                print('\r' + '{}  next in {:>2}  {} chews'.format(
                    clock(passed // speed), -(-(WORTH - passed % WORTH) // speed),
                    bites(passed, CHEW, speed)
                    )[:width].ljust(width), end='', flush=True)
            time.sleep(max(0, start + (passed + 1) / speed - time.monotonic()))
            passed += 1
            if passed % WORTH:
                continue
            if not furnace.mix:
                coins = purse.moods if purse else made
                fewest = min(coins[e] for e in EMOTIONS)
                mix = find_way(rng.choice([e for e in EMOTIONS if coins[e] == fewest]),
                               elements, rng)
            element = mix[len(furnace.mix)]
            _, emotion = furnace.send(element)
            text = '{}  {:<14}{} of {}'.format(clock(passed // speed), element.name,
                                             furnace.heat or FULL, FULL)
            if emotion:
                made[emotion] += 1
                if purse:
                    purse.feel(emotion)
                text += ', fires: 1 {} coin'.format(emotion)
            print(('\r' + ' ' * width + '\r' if live else '') + text, flush=True)
    except KeyboardInterrupt:
        print('\nStopped.')
    print('\nTIME  {}: {} bites, or {} chews'.format(
        clock(passed // speed), bites(passed, 1, speed), bites(passed, CHEW, speed)))
    print('  Elements: {}. Coins: {}.'.format(passed // WORTH, sum(made.values())))
    if furnace.mix:
        print('  The {} left in the furnace made no coin.'.format(
            ' and '.join(e.name for e in furnace.mix)))
    print('  ' + full_set(purse) if purse else
          '  This was a demonstration, so the coins were not kept.')


def show_year(year, elements, now):
    """Share a year out among the elements, in turns of WORTH seconds."""
    start, points = datetime(year, 1, 1), (365 + calendar.isleap(year)) * DAY
    turns, extra = divmod(points // WORTH, len(elements))
    sets = points // (len(EMOTIONS) * SET * FULL)
    print('The year {} is worth {:,} points, at one a second.'.format(year, points))
    print('  Furnace: {:,} elements, {:,} coins, {:,} full sets or {:,} lithium.'.format(
        points // WORTH, points // FULL, sets, sets // BLOBS))
    print('  Share: {:,} turns of {} seconds for each element, or {} days {}.'.format(
        turns, WORTH, turns * WORTH // DAY, clock(turns * WORTH % DAY)))
    print('  The first {} elements get one more turn, so nothing is left over.\n'.format(extra))
    begins = 0
    for n, element in enumerate(elements):
        ends = begins + (turns + (n < extra)) * WORTH
        print('  {:>3}  {:<3}{:<15}from {:%b %d, %H:%M:%S}{}'.format(
            element.number, element.symbol, element.name, start + timedelta(seconds=begins),
            '  <- now' if begins <= (now - start).total_seconds() < ends else ''))
        begins = ends


def read(prompt):
    answer = input(prompt).strip().lower()
    if answer == 'q':
        raise EOFError
    return answer


def play(purse, elements):
    furnace = Furnace()
    print('Create elements by name, symbol or number. Each is worth {}, and the furnace fires '
          'at {}.\nType moods to see your coins, craft to make a blob, or q to quit.'.format(
              WORTH, FULL))
    while True:
        text = read('\n[{}] Create element {} of {}: '.format(
            progress(purse, furnace.heat), len(furnace.mix) + 1, FULL // WORTH))
        if text == 'moods':
            show_moods(purse)
            continue
        if text == 'craft':
            craft(purse)
            continue
        element = find(text, elements)
        if not element:
            print('  No element has that name, symbol or number. Try gold, Au or 79.')
            continue
        lines, emotion = furnace.send(element)
        print('\n'.join(lines))
        if emotion:
            purse.feel(emotion)
            show_moods(purse)


def main():
    parser = argparse.ArgumentParser(description='Smelt elements into mood coins.')
    parser.add_argument('elements', nargs='*', help='three elements, by name, symbol or number')
    parser.add_argument('--road', nargs='?', const='new', choices=('new',) + EMOTIONS,
                        metavar='EMOTION',
                        help='travel to an emotion (default: one you have not found)')
    parser.add_argument('--timer', nargs='?', type=int, const=len(EMOTIONS) * SET * FULL,
                        metavar='SECONDS', help='let the clock feed the furnace '
                                                '(default %(const)s seconds, a full set)')
    parser.add_argument('--lithium', action='store_true',
                        help='burn 1 lithium to run the timer at double speed for a full set')
    parser.add_argument('--auto', action='store_true',
                        help='let the furnace choose, without keeping the coin')
    parser.add_argument('--craft', action='store_true',
                        help='turn full sets of mood coins into blobs, and blobs into lithium')
    parser.add_argument('--moods', action='store_true', help='show your mood coins')
    parser.add_argument('--year', nargs='?', type=int, const=datetime.now().year,
                        help='share a year out among the elements (default: this year)')
    parser.add_argument('--circuit', action='store_true', help='show how the parts are wired')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that keeps your coins (default %(default)s)')
    parser.add_argument('--seed', type=int, help='repeat a particular run')
    args = parser.parse_args()
    if args.circuit:
        show_circuit()
        return
    if args.year is not None:
        if not 1 <= args.year <= 9999:
            parser.error('the year must be from 1 to 9999')
        show_year(args.year, load_elements(), datetime.now())
        return
    if args.moods or args.craft:
        (craft if args.craft else show_moods)(Purse(args.purse))
        return
    if bool(args.road) + bool(args.elements) + (args.timer is not None) + args.lithium > 1:
        parser.error('use only one of these: three elements, --road, --timer or --lithium')
    if args.lithium and args.auto:
        parser.error('--auto keeps no coins, so it would waste the lithium')
    if args.timer is not None and not 1 <= args.timer <= DAY:
        parser.error('the timer runs for 1 to {} seconds'.format(DAY))
    elements, rng = load_elements(), random.Random(args.seed)
    mix = [find(text, elements) for text in args.elements]
    if None in mix:
        parser.error('no element is called ' + args.elements[mix.index(None)])
    if mix and len(mix) != FULL // WORTH:
        parser.error('the furnace takes exactly {} elements'.format(FULL // WORTH))
    purse = None if args.auto else Purse(args.purse)
    try:
        if args.timer:
            run_timer(args.timer, elements, rng, purse)
        elif args.lithium:
            run_lithium(elements, rng, purse)
        elif args.road:
            new = [e for e in EMOTIONS if not (purse and purse.moods[e])]
            goal = rng.choice(new or EMOTIONS) if args.road == 'new' else args.road
            travel(goal, elements, rng, purse)
        elif args.auto or mix:
            smelt(mix or rng.sample(elements, FULL // WORTH), purse)
        else:
            play(purse, elements)
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')


if __name__ == '__main__':
    main()
