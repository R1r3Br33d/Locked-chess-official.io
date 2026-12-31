"""Mood Furnace: smelt elements into a mood, an emotion and a mood coin.

Create three elements. Each is worth 10, and at 30 the furnace fires. The signal
then runs through parts that are wired together, each fed by the ones before it:

    FUNCTION > ACTION > TRIGGER > RELAYS > CHIPS > COIN

One relay weighs the mix and the other looks for elements from the same row of the
periodic table. Together they set the mood:

                two or more share a row    every row is different
    light       bright                     tense
    heavy       steady                     low

    python mood_furnace.py                      create elements and collect coins
    python mood_furnace.py carbon oxygen iron   smelt these three
    python mood_furnace.py --auto               watch a random mix (the coin is not kept)
    python mood_furnace.py --moods              show the mood coins you have
    python mood_furnace.py --circuit            show how the parts are wired

Coins are kept in the same purse as your Cube Quest coins. The moods are rules of
this game, not facts about the elements.
"""
import argparse
import csv
import random
from collections import Counter, namedtuple
from decimal import Decimal
from pathlib import Path

from cube_quest import EMOTIONS, MOODS, PURSE_FILE, Purse
from operations import solve

WORTH, FULL = 10, 30    # what each element is worth, and what the furnace needs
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
    Part('COIN', 'coin', ('mood', 'emotion'), 'mints the coin and empties the furnace'))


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


def show_moods(purse):
    print('\nMOOD COINS')
    for mood, emotions in MOODS.items():
        print('  {:<8}{}'.format(mood, ', '.join(
            '{} {}'.format(purse.moods[e], e) for e in emotions)))
    print('  Found {} of {} emotions.'.format(sum(purse.moods[e] > 0 for e in EMOTIONS),
                                              len(EMOTIONS)))


def smelt(mix, purse=None):
    """Smelt a full mix, and keep the coin if there is a purse."""
    furnace = Furnace()
    for element in mix:
        lines, emotion = furnace.send(element)
        print('\n'.join(lines) + '\n')
    if purse:
        purse.feel(emotion)
        print('The {} coin is in your purse.'.format(emotion))
    else:
        print('This was a demonstration, so the coin was not kept.')


def play(purse, elements):
    furnace = Furnace()
    print('Create elements by name, symbol or number. Each is worth {}, and the furnace '
          'fires at {}.\nType moods to see your coins, or q to quit.'.format(WORTH, FULL))
    try:
        while True:
            text = input('\nCreate element {} of {}: '.format(
                len(furnace.mix) + 1, FULL // WORTH)).strip().lower()
            if text == 'q':
                break
            if text == 'moods':
                show_moods(purse)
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
    except (EOFError, KeyboardInterrupt):
        print()
    print('Stopped.')


def main():
    parser = argparse.ArgumentParser(description='Smelt elements into mood coins.')
    parser.add_argument('elements', nargs='*', help='three elements, by name, symbol or number')
    parser.add_argument('--auto', action='store_true', help='smelt a random mix')
    parser.add_argument('--moods', action='store_true', help='show your mood coins')
    parser.add_argument('--circuit', action='store_true', help='show how the parts are wired')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that keeps your coins (default %(default)s)')
    parser.add_argument('--seed', type=int, help='repeat a particular random mix')
    args = parser.parse_args()
    if args.circuit:
        show_circuit()
        return
    if args.moods:
        show_moods(Purse(args.purse))
        return
    elements = load_elements()
    if args.auto:
        smelt(random.Random(args.seed).sample(elements, FULL // WORTH))
    elif args.elements:
        mix = [find(text, elements) for text in args.elements]
        if None in mix:
            parser.error('no element is called ' + args.elements[mix.index(None)])
        if len(mix) != FULL // WORTH:
            parser.error('the furnace takes exactly {} elements'.format(FULL // WORTH))
        smelt(mix, Purse(args.purse))
    else:
        play(Purse(args.purse), elements)


if __name__ == '__main__':
    main()
