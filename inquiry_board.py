"""Inquiry Board: assemble an electronic circuit by answering a question for each task.

Every run designs a small battery-powered LED light: a new battery, LED color
and current limit. Assembling it takes ten task cards. Each card asks one of the
six questions (who, what, when, where, why, how), and a right answer finishes
the task and fits its part. Some cards stay locked until others are done.

    python inquiry_board.py            choose cards and assemble the circuit
    python inquiry_board.py --auto     see every task answered, with reasons
    python inquiry_board.py --seed 7   repeat a particular circuit

A right first answer pays 1 ore of the metal for its question, such as gold for Who. The ore
goes in the same purse as Cube Quest.

The numbers are worked out for each circuit with Ohm's law. LED voltages are
typical values, so check the data sheet of a real part before you build.
"""
import argparse
import csv
import random
from collections import namedtuple
from pathlib import Path

from cube_quest import ASKS, PURSE_FILE, Purse

BATTERIES = {3: 'two AA cells', 4.5: 'three AA cells', 6: 'four AA cells',
             9: 'one 9 V block', 12: 'eight AA cells'}
LEDS = {'red': 2.0, 'yellow': 2.1, 'green': 2.2, 'blue': 3.2, 'white': 3.2}     # typical volts
LIMITS = (5, 10, 15)    # milliamps
STANDARD = [n * 10 ** power for power in range(4) for n in
            (10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82)]     # E12 series, ohms
BANDS = ('black', 'brown', 'red', 'orange', 'yellow', 'green', 'blue', 'violet', 'gray', 'white')
# The main element that does each part's job.
PARTS = {'circuit board': ('copper', 'carries the current between parts'),
         'solder': ('tin', 'joins each part to the board'),
         'battery': ('zinc', 'gives up the electrons that flow'),
         'switch': ('silver', 'makes the contacts that open and close'),
         'resistor': ('carbon', 'limits the current'),
         'capacitor': ('aluminum', 'stores a little charge'),
         'LED': ('gallium', 'gives off the light')}

# needs lists the cards that must be done first; fits lists the parts a card adds.
# wrong maps each wrong option to the reason it is ruled out.
Card = namedtuple('Card', 'stage asks question right wrong why needs fits')


def ohms(value):
    """A resistance such as 470 Ω or 1.2 kΩ."""
    return '{:g} kΩ'.format(value / 1000) if value >= 1000 else '{:g} Ω'.format(value)


def bands(value):
    """The four color bands of a 5% resistor. Values are 10 ohms or more."""
    digits, zeros = value, 0
    while digits >= 100:
        digits, zeros = digits // 10, zeros + 1
    return ' '.join([BANDS[digits // 10], BANDS[digits % 10], BANDS[zeros], 'gold'])


class Circuit:
    """Battery, switch, resistor and LED in one loop, with a capacitor across the supply."""

    def __init__(self, rng):
        while True:
            self.volts = rng.choice(sorted(BATTERIES))
            self.color = rng.choice(sorted(LEDS))
            self.drop = LEDS[self.color]
            self.limit = rng.choice(LIMITS)
            if self.volts - self.drop >= 0.9:
                break
        # Tenths of a volt keep this exact: volts / milliamps * 1000 = ohms.
        self.least = round((self.volts - self.drop) * 10) * 100 / self.limit
        self.resistor = next(r for r in STANDARD if r >= self.least)

    def current(self, volts, resistance=None):
        """Milliamps through a resistor."""
        return volts / (resistance or self.resistor) * 1000

    def draw(self, fitted):
        def part(name, picture):
            return picture if name in fitted else '?' * len(picture)

        rail = '───'.join(['({})'.format(part('battery', '+')),
                           '[{}]'.format(part('switch', 'switch')),
                           '[{}]'.format(part('resistor', ohms(self.resistor))),
                           '[{}]'.format(part('LED', self.color + ' LED ►|')),
                           '({})'.format(part('battery', '–'))])
        return '  {}\n  {} across the battery: [{}]'.format(
            rail, 'Capacitor', part('capacitor', '+ ┤├ –'))


def make_cards(c, rng):
    """The ten task cards for a circuit."""
    spare = c.volts - c.drop
    near = STANDARD.index(c.resistor)
    low, high = STANDARD[near - 1], STANDARD[near + 6]
    first, second, zeros, _ = bands(c.resistor).split()
    up = BANDS[BANDS.index(zeros) + 1]
    down = 'gold' if zeros == 'black' else BANDS[BANDS.index(zeros) - 1]    # gold is a tenth
    swapped = (second, first) if second not in ('black', first) else (first, BANDS[
        (BANDS.index(second) + 1) % 10])

    def color(*names):
        return ' '.join(names + ('gold',))

    def milliamps(value):
        return '{:.1f} mA'.format(value)

    def resistance(volts):
        return ohms(float('{:.3g}'.format(volts * 1000 / c.limit)))

    return [
        Card('PLAN', 'Why', 'Why does the LED need a resistor?',
             'To limit the current', {
                 'To raise the voltage': 'a resistor can only use up voltage',
                 'To store the energy': 'that is what a capacitor does',
                 'To turn the LED on': 'that is what the switch does'},
             'An LED barely resists current by itself, so without a limit it burns out.', (), ()),
        Card('PLAN', 'What', 'What is the least resistance that keeps the current to {} mA?'.format(
                 c.limit), resistance(spare), {
                     resistance(c.volts): "that leaves out the LED's {:g} V".format(c.drop),
                     resistance(c.drop): "that uses the LED's voltage, not the resistor's",
                     resistance(c.volts + c.drop): 'the LED takes voltage away, it adds none'},
             '({:g} V - {:g} V) / {} mA = {}'.format(
                 c.volts, c.drop, c.limit, resistance(spare)), (0,), ()),
        Card('PLAN', 'What', 'What is the best standard resistor for that?', ohms(c.resistor), {
                 ohms(low): 'the current would pass {} mA'.format(c.limit),
                 ohms(STANDARD[near - 2]): 'the current would pass {} mA'.format(c.limit),
                 ohms(high): 'it is safe, but dimmer than it needs to be'},
             'It is the first standard value that is not below {}.'.format(resistance(spare)),
             (1,), ()),
        Card('PLAN', 'What', 'What color bands does a {} resistor have?'.format(ohms(c.resistor)),
             bands(c.resistor), {
                 color(*swapped, zeros): 'the first two bands are the wrong digits',
                 color(first, second, up): 'that is ten times too much',
                 color(first, second, down): 'that is ten times too little'},
             'Two digits, then the number of zeros. Gold means within 5%.', (2,), ()),
        Card('BUILD', 'Who', 'Who should wear eye protection while you solder and trim wires?',
             'Everyone nearby', {
                 'Only the person soldering': 'hot solder and cut wires can fly further',
                 'Only the person watching': 'the person soldering is the closest',
                 'No one, if you are careful': "care doesn't stop a flying wire"},
             'Solder can spit, and trimmed wires fly.', (), ()),
        Card('BUILD', 'When', 'When does the flat resistor go in?',
             'First, before the taller parts', {
                 'Last, after the taller parts': 'tall parts would hold it off the board',
                 'After the battery is connected': 'never solder a powered circuit',
                 'After the first full test': "the circuit can't work without it"},
             'Low parts first, so the board lies flat when you turn it over to solder.',
             (3, 4), ('resistor',)),
        Card('BUILD', 'Where', "Where does the LED's long leg point?",
             'Toward battery plus', {
                 'Toward battery minus': 'an LED only conducts one way, so it would stay dark',
                 'Either way works': 'an LED only conducts one way',
                 'Both legs to plus': 'then no current could flow through it'},
             'The long leg is the positive one.', (5,), ('LED',)),
        Card('BUILD', 'Where', "Where does the capacitor's striped side go?",
             'To battery minus', {
                 'To battery plus': 'backwards, this kind of capacitor can burst',
                 'Either way works': 'backwards, this kind of capacitor can burst',
                 'It is left loose': 'both legs must be connected'},
             'The stripe marks the negative leg.', (5,), ('capacitor',)),
        Card('TEST', 'When', 'When do you connect the battery?',
             'Once every joint is checked', {
                 'Before you solder': 'never solder a powered circuit',
                 'While you solder': 'never solder a powered circuit',
                 'As soon as the LED is fitted': 'a short circuit could still be hiding'},
             'Look for wrong directions and solder bridges first.', (6, 7), ('switch', 'battery')),
        Card('TEST', 'How', 'How much current should flow when you switch it on?',
             milliamps(c.current(spare)), {
                 milliamps(c.current(c.volts)): "that leaves out the LED's {:g} V".format(c.drop),
                 milliamps(c.current(c.volts + c.drop)):
                     'the LED takes voltage away, it adds none',
                 milliamps(c.current(spare) * 10): 'the decimal point has moved'},
             '({:g} V - {:g} V) / {} = {}, within the {} mA limit'.format(
                 c.volts, c.drop, ohms(c.resistor), milliamps(c.current(spare)), c.limit),
             (8,), ())]


def show_parts():
    """Print the parts and the element that does each one's job."""
    path = Path(__file__).with_name('elements.csv')
    with open(path, encoding='utf-8', newline='') as f:
        elements = {row['name'].lower(): row for row in csv.DictReader(f)}
    print('\nPARTS           element        cube place')
    for part, (element, job) in PARTS.items():
        row = elements[element]
        print('  {:<14}{:<15}{:<8}{}'.format(
            part, '{} ({})'.format(element, row['symbol']), row['cube_place'], job))


def show_board(c, cards, done):
    print('\nINQUIRY BOARD')
    for stage in ('PLAN', 'BUILD', 'TEST'):
        print('  ' + stage)
        for number, card in enumerate(cards):
            if card.stage == stage:
                ready = all(n in done for n in card.needs)
                state = 'done' if number in done else 'ask' if ready else 'locked'
                print('    {:>2}  {:<7}{:<6} {}'.format(
                    number + 1, state, card.asks, card.question if state != 'locked' else
                    'needs ' + ', '.join(str(n + 1) for n in card.needs if n not in done)))
    print('\n' + c.draw({part for n in done for part in cards[n].fits}))


def ask(card, rng, auto):
    """Ask a card's question until it is right. Returns whether the first answer was right."""
    options = [card.right] + list(card.wrong)
    rng.shuffle(options)
    print('\n[{}] {}'.format(card.asks, card.question))
    for letter, option in zip('abcd', options):
        print('  {}) {}'.format(letter, option))
    first = True
    while True:
        answer = ('abcd'[options.index(card.right)] if auto
                  else read('  Your answer (a-d, q to quit): '))
        if answer not in ('a', 'b', 'c', 'd'):
            continue
        choice = options['abcd'.index(answer)]
        if choice == card.right:
            print('  {} {}'.format('=> {}) {}.'.format(answer, choice) if auto else 'Right.',
                                   card.why))
            if card.fits:
                print('  Fitted: ' + ', '.join(card.fits))
            return first
        print('  Not that one: {}. Try again.'.format(card.wrong[choice]))
        first = False


def read(prompt):
    answer = input(prompt).strip().lower()
    if answer == 'q':
        raise EOFError
    return answer


def play(rng, auto, purse=None):
    c = Circuit(rng)
    cards = make_cards(c, rng)
    done, firsts = set(), 0
    print('TASK: assemble a {} LED light for a {:g} V battery ({}), using at most {} mA.'.format(
        c.color, c.volts, BATTERIES[c.volts], c.limit))
    show_parts()
    try:
        while len(done) < len(cards):
            ready = [n for n, card in enumerate(cards)
                     if n not in done and all(need in done for need in card.needs)]
            number = ready[0]
            if not auto:
                show_board(c, cards, done)
                if len(ready) > 1:
                    answer = read('  Choose a card ({}, q to quit): '.format(
                        ', '.join(str(n + 1) for n in ready)))
                    if answer not in [str(n + 1) for n in ready]:
                        print('  That card is not open.')
                        continue
                    number = int(answer) - 1
            first = ask(cards[number], rng, auto)
            firsts += first
            if first and purse and not auto:
                ore = ASKS[cards[number].asks]
                purse.gain(ore)
                print('  You collect 1 {}.'.format(ore))
            done.add(number)
        show_board(c, cards, done)
        print('\nAssembled: the {} LED is lit.'.format(c.color))
        if not auto:
            print('Right first time: {} of {}'.format(firsts, len(cards)))
    except (EOFError, KeyboardInterrupt):
        print('\nStopped with {} of {} tasks done.'.format(len(done), len(cards)))


def main():
    parser = argparse.ArgumentParser(description='Assemble a circuit by answering questions.')
    parser.add_argument('--auto', action='store_true', help='let the board answer itself')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that keeps your ore (default %(default)s)')
    parser.add_argument('--seed', type=int, help='repeat a particular circuit')
    args = parser.parse_args()
    play(random.Random(args.seed), args.auto, None if args.auto else Purse(args.purse))


if __name__ == '__main__':
    main()
