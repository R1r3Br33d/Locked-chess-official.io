"""Rawling Mates: match two flakes of raw ore to make one whole ore.

    python rawling_mates.py               find the mates of 10 flakes and earn ore
    python rawling_mates.py --rounds 25   play for longer
    python rawling_mates.py --places 4    use finer flakes, such as .2567 (up to 6 places)
    python rawling_mates.py --mate .347   see the mate of one flake on the abacus
    python rawling_mates.py --sift .9 .347 .045 .653 .003      sort flakes on the sift screen
    python rawling_mates.py --crane       lift the sizes you have missed

A rawling is a flake of ore, from .001 to .999. Its mate is the flake that brings it to
exactly 1, so the mate of .347 is .653. There are 499 pairs, and .500 mates with its own twin.

The abacus has 9 tenths, 9 hundredths and 10 thousandths. Together the beads make 1.000, so
when you slide a flake's beads to the left, the beads that stay on the right are its mate. A finer
flake adds a rod for each extra place, and the last rod is always the one with 10 beads.

The sift screen sorts flakes by size. Each screen has smaller holes than the one above, and a
flake stays on the first screen whose holes it can't fall through. Chunks stay on top, then
grains, then fines, and dust falls to the tray.

In the game, a size you miss sinks a level. After every 5 flakes, and at the end, the crane
gives you an extra flake of your lowest size, and lifts it a level if you match it first time.
"""
import argparse
import random
import re
from collections import Counter
from textwrap import wrap

from cube_quest import FLAKES, METALS, PURSE_FILE, Purse, positive, run_crane, show_crane

RODS = ('tenths', 'hundredths', 'thousandths', 'ten-thousandths', 'hundred-thousandths',
        'millionths')
WHOLE = 10 ** len(RODS)     # flakes are counted in millionths, so every sum is exact
PLACES = 3      # the fewest places a flake is written with
BEAD = '●'
HOLES = dict(zip(FLAKES, (WHOLE // 2, WHOLE // 10, WHOLE // 100, 1)))   # dust: the tray
SCREENS = ('#       #       #', '#   #   #   #   #', '# # # # # # # # #', '_' * 17)


def flake_text(flake):
    digits = '{:0{}}'.format(flake, len(RODS))
    return '.' + digits[:PLACES] + digits[PLACES:].rstrip('0')


def read_flake(text):
    """Read .347, 0.347 or 347 as millionths. Return None if it is not a flake."""
    match = re.fullmatch(r'0?\.([0-9]{1,6})|([0-9]{3,6})', text.strip())
    if not match:
        return None
    return int((match[1] or match[2]).ljust(len(RODS), '0')) or None


def beads(flake):
    """The beads to slide on each rod, as (rod, beads slid, beads left)."""
    digits = [int(digit) for digit in flake_text(flake)[1:]]
    held = [9] * (len(digits) - 1) + [10]
    return [(rod, slid, have - slid) for rod, slid, have in zip(RODS, digits, held)]


def abacus(flake):
    """Draw a flake on the left and its mate on the right."""
    lines = ['  {:<21}{:<21}{}'.format('', 'flake ' + flake_text(flake),
                                       'mate ' + flake_text(WHOLE - flake))]
    for rod, slid, left in beads(flake):
        lines.append('  {:<21}{:<21}{}'.format(
            rod, ' '.join(BEAD * slid) or '-', ' '.join(BEAD * left) or '-'))
    if not beads(flake)[-1][1]:
        lines.append('  The 10 thousandths on the right make 1 more hundredth.')
    return '\n'.join(lines)


def show_mate(flake):
    print(abacus(flake))
    print('  {} + {} = 1 whole ore'.format(flake_text(flake), flake_text(WHOLE - flake)))


def scarcest(purse):
    """The ore you have least of, so that matching flakes fills your gaps."""
    return min(METALS, key=lambda metal: purse.ores[metal])


def ore_text(total):
    """Write a total that can be more than 1, such as 2.204."""
    return str(total // WHOLE) + flake_text(total % WHOLE)


def size(flake):
    """The first screen the flake can't fall through."""
    return next(name for name in FLAKES if flake >= HOLES[name])


def pick(name, rng, places=PLACES):
    """A random flake of one size."""
    step = 10 ** (len(RODS) - places)       # the smallest flake in this game
    top = {'chunks': WHOLE, 'grains': HOLES['chunks'], 'fines': HOLES['grains'],
           'dust': HOLES['fines']}[name]
    return rng.randrange(max(step, HOLES[name]) // step, top // step) * step


def find_mates(flakes):
    """Pair up flakes that make exactly 1, using each flake once."""
    left, pairs = Counter(flakes), []
    for flake in sorted(flakes, reverse=True):
        mate = WHOLE - flake
        if left[flake] and left[mate] > (flake == mate):
            left.subtract([flake, mate])
            pairs.append((flake, mate))
    return pairs


def sift(flakes):
    """Sort flakes through the screens, largest first, and point out any mates."""
    print('THE SIFT SCREEN: {} flake{}, {} ore\n'.format(
        len(flakes), '' if len(flakes) == 1 else 's', ore_text(sum(flakes))))
    for name, screen in zip(FLAKES, SCREENS):
        stay = sorted((f for f in flakes if size(f) == name), reverse=True)
        holes = 'tray' if name == 'dust' else 'holes ' + flake_text(HOLES[name])
        lines = wrap(' '.join(map(flake_text, stay)), 48) or ['-']
        print('  |{}|  {:<13}{:<8}{}'.format(screen, holes, name, lines[0]))
        for line in lines[1:]:
            print(' ' * 44 + line)
    pairs = find_mates(flakes)
    print('\nMates: ' + (', '.join('{} + {}'.format(flake_text(f), flake_text(m))
                                  for f, m in pairs) or 'none here'))


def ask(flake, purse, places=PLACES):
    """Repeat a flake until its mate is found. Return 'right', 'helped' or 'missed'."""
    purse.load()    # the garden or a game may have changed it
    metal, result = scarcest(purse), 'right'
    step = 10 ** (len(RODS) - places)
    print('{} {}, from the {}'.format(flake_text(flake), metal, size(flake)))
    while True:
        text = input('  Its mate: ').strip().lower()
        if text == 'q':
            raise EOFError
        if text == 'abacus':
            print(abacus(flake))
            result = 'helped' if result == 'right' else result
            continue
        mate = read_flake(text)
        if not mate:
            print('  Type a flake from {} to {}, such as .250.'.format(
                flake_text(step), flake_text(WHOLE - step)))
            continue
        total = flake + mate
        if total == WHOLE:
            break
        print('  {} + {} = {}, which is {} too {}. Try again.'.format(
            flake_text(flake), flake_text(mate), ore_text(total),
            flake_text(abs(WHOLE - total)), 'much' if total > WHOLE else 'little'))
        result = 'missed' if result == 'right' else result
    if result == 'right':
        purse.gain(metal)
    print('  Mates! They make 1 whole ore.' + (
        ' You earn 1 {}.'.format(metal) if result == 'right' else ''))
    return result


def lift(name, rng, purse, places=PLACES):
    print('\nPlatelet: lifting {}'.format(name))
    purse.settle(name, ask(pick(name, rng, places), purse, places) == 'right')


def play(purse, rounds, rng, places=PLACES):
    print('Type the mate that brings each flake to exactly 1. A right first answer earns 1 ore.\n'
          'Type abacus for help with a flake (it then earns no ore), or q to quit.')
    try:
        for number in range(1, rounds + 1):
            name = rng.choice(FLAKES)
            print('\nFlake {} of {}: '.format(number, rounds), end='')
            if ask(pick(name, rng, places), purse, places) == 'missed':
                purse.sink(name)
            if (number % 5 == 0 or number == rounds) and purse.lowest(FLAKES):
                lift(purse.lowest(FLAKES), rng, purse, places)
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')
    purse.load()
    show_crane(purse, FLAKES)
    print('\nYour ore: ' + ', '.join('{} {}'.format(purse.ores[m], m) for m in METALS))


def main():
    parser = argparse.ArgumentParser(description='Match flakes of ore that add up to 1.')
    parser.add_argument('--mate', metavar='FLAKE', help='show the mate of one flake')
    parser.add_argument('--sift', metavar='FLAKE', nargs='*',
                        help='sort flakes by size, and find mates (default: 12 flakes to try)')
    parser.add_argument('--crane', action='store_true', help='lift the sizes you have missed')
    parser.add_argument('--rounds', type=positive, default=10,
                        help='how many flakes to match (default 10)')
    parser.add_argument('--places', type=int, choices=range(PLACES, len(RODS) + 1),
                        default=PLACES, help='how fine the flakes are (default 3)')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that keeps your ore (default %(default)s)')
    parser.add_argument('--seed', type=int, help='repeat a particular run')
    args = parser.parse_args()
    rng = random.Random(args.seed)
    if args.sift is not None:
        texts = ' '.join(args.sift).replace(',', ' ').split()
        flakes = [read_flake(text) for text in texts]
        if None in flakes:
            parser.error('{} is not a flake: type numbers between 0 and 1, with up to {} '
                         'places'.format(texts[flakes.index(None)], len(RODS)))
        if not flakes:      # a tray to try it on, with four pairs of mates mixed in
            flakes = [pick(rng.choice(FLAKES), rng, args.places) for _ in range(8)]
            flakes += [WHOLE - flake for flake in flakes[:4]]
        sift(flakes)
    elif args.mate is not None:
        flake = read_flake(args.mate)
        if not flake:
            parser.error('a flake is a number between 0 and 1, with up to {} places'.format(
                len(RODS)))
        show_mate(flake)
    elif args.crane:
        purse = Purse(args.purse)
        run_crane(purse, FLAKES, lambda name: lift(name, rng, purse, args.places))
    else:
        play(Purse(args.purse), args.rounds, rng, args.places)


if __name__ == '__main__':
    main()
