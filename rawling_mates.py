"""Rawling Mates: match two flakes of raw ore to make one whole ore.

    python rawling_mates.py               find the mates of 10 flakes and earn ore
    python rawling_mates.py --rounds 25   play for longer
    python rawling_mates.py --places 4    use finer flakes, such as .2567 (up to 6 places)
    python rawling_mates.py --mate .347   see the mate of one flake on the abacus

A rawling is a flake of ore, from .001 to .999. Its mate is the flake that brings it to
exactly 1, so the mate of .347 is .653. There are 499 pairs, and .500 mates with its own twin.

The abacus has 9 tenths, 9 hundredths and 10 thousandths. Together the beads make 1.000, so
when you slide a flake's beads to the left, the beads that stay on the right are its mate. A finer
flake adds a rod for each extra place, and the last rod is always the one with 10 beads.
"""
import argparse
import random
import re

from cube_quest import METALS, PURSE_FILE, Purse, positive

RODS = ('tenths', 'hundredths', 'thousandths', 'ten-thousandths', 'hundred-thousandths',
        'millionths')
WHOLE = 10 ** len(RODS)     # flakes are counted in millionths, so every sum is exact
PLACES = 3      # the fewest places a flake is written with
BEAD = '●'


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


def play(purse, rounds, rng, places=PLACES):
    step = 10 ** (len(RODS) - places)       # the smallest flake in this game
    print('Type the mate that brings each flake to exactly 1. A right first answer earns 1 ore.\n'
          'Type abacus for help with a flake (it then earns no ore), or q to quit.')
    earned = 0
    try:
        for number in range(1, rounds + 1):
            purse.load()    # the garden or a game may have changed it
            metal, flake = scarcest(purse), rng.randrange(1, WHOLE // step) * step
            print('\nFlake {} of {}: {} {}'.format(number, rounds, flake_text(flake), metal))
            first = True
            while True:
                text = input('  Its mate: ').strip().lower()
                if text == 'q':
                    raise EOFError
                if text == 'abacus':
                    print(abacus(flake))
                    first = False
                    continue
                mate = read_flake(text)
                if not mate:
                    print('  Type a flake from {} to {}, such as .250.'.format(
                        flake_text(step), flake_text(WHOLE - step)))
                    continue
                total = flake + mate
                if total == WHOLE:
                    break
                print('  {} + {} = {}{}, which is {} too {}. Try again.'.format(
                    flake_text(flake), flake_text(mate), total // WHOLE,
                    flake_text(total % WHOLE), flake_text(abs(WHOLE - total)),
                    'much' if total > WHOLE else 'little'))
                first = False
            if first:
                purse.load()
                purse.ores[metal] += 1
                purse.write()
                earned += 1
            print('  Mates! They make 1 whole ore.' + (
                ' You earn 1 {}.'.format(metal) if first else ''))
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')
    print('\nOre earned: {}. You have: {}'.format(
        earned, ', '.join('{} {}'.format(purse.ores[m], m) for m in METALS)))


def main():
    parser = argparse.ArgumentParser(description='Match flakes of ore that add up to 1.')
    parser.add_argument('--mate', metavar='FLAKE', help='show the mate of one flake')
    parser.add_argument('--rounds', type=positive, default=10,
                        help='how many flakes to match (default 10)')
    parser.add_argument('--places', type=int, choices=range(PLACES, len(RODS) + 1),
                        default=PLACES, help='how fine the flakes are (default 3)')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that keeps your ore (default %(default)s)')
    parser.add_argument('--seed', type=int, help='repeat a particular run')
    args = parser.parse_args()
    if args.mate is not None:
        flake = read_flake(args.mate)
        if not flake:
            parser.error('a flake is a number between 0 and 1, with up to {} places'.format(
                len(RODS)))
        show_mate(flake)
    else:
        play(Purse(args.purse), args.rounds, random.Random(args.seed), args.places)


if __name__ == '__main__':
    main()
