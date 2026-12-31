"""DNA ladder: rungs, X and Y, and what comes from a mother and a father.

    python dna_ladder.py cat              write a word on the rungs of a ladder
    python dna_ladder.py ATGGCA           build a ladder from DNA letters (use capitals)
    python dna_ladder.py --parents        XX and XY: who gives what
    python dna_ladder.py --trait Nn N     a gene on the X, such as color blindness
    python dna_ladder.py --line           the maternal line and the paternal line

DNA is a twisted ladder. Each RUNG is a pair of letters: A always meets T, and G meets C.
So one side tells you the other.

The two sides of a ladder are not your mother and your father. You have two whole ladders of
each chromosome: the MATERNAL one came from your mother, and the PATERNAL one from your father.

The rungs, X and Y are real biology. Writing words in rungs is a code made up here.
"""
import argparse
from collections import Counter

PAIR = {'A': 'T', 'T': 'A', 'G': 'C', 'C': 'G'}
BONDS = {'A': 2, 'T': 2, 'G': 3, 'C': 3}            # hydrogen bonds that hold a rung together
RUNG = {2: '==', 3: '##'}
PER_TURN = 10.5                                     # rungs in one twist of the ladder
STEP = 0.34                                         # nanometres from one rung to the next
BASES = 'ACGT'
SIGNS = "abcdefghijklmnopqrstuvwxyz0123456789 .,?!'-"      # three rungs make 64 codes: plenty
CODE = {sign: BASES[n // 16] + BASES[n // 4 % 4] + BASES[n % 4] for n, sign in enumerate(SIGNS)}
SIGN = {code: sign for sign, code in CODE.items()}
MOST = 200                                          # characters to draw at once
CHILD = {'XX': 'usually a daughter', 'XY': 'usually a son'}
MOTHERS, FATHERS = ('NN', 'Nn', 'nn'), ('N', 'n')


# ---- the ladder

def is_dna(text):
    return bool(text) and set(text) <= set(BASES)


def encode(text):
    """Write text in DNA letters, three for each character."""
    low = text.lower().replace('\u2019', "'")
    lost = sorted(set(low) - set(CODE))
    if lost:
        raise ValueError("I can't write this on the ladder: " + ' '.join(lost))
    return ''.join(CODE[sign] for sign in low)


def decode(side):
    """Read DNA letters back as text, or return nothing if they don't spell any."""
    codes = [side[i:i + 3] for i in range(0, len(side), 3)]
    return ''.join(SIGN[code] for code in codes) if all(code in SIGN for code in codes) else ''


def other_side(side):
    return ''.join(PAIR[base] for base in side)


def draw(side, signs=''):
    """Print one rung on each line, with the letter it helps to spell."""
    print('\n    side 1   side 2')
    for i, base in enumerate(side):
        print('       {} {} {}{}'.format(base, RUNG[BONDS[base]], PAIR[base],
                                         '     ' + signs[i // 3] if signs and i % 3 == 1 else ''
                                         ).rstrip())


def show(text):
    text = text.strip()
    if not text:
        raise ValueError('Type a word, or DNA letters such as ATGGCA.')
    if len(text) > MOST:
        raise ValueError('That is too long to draw. Use up to {} characters.'.format(MOST))
    dna = is_dna(text)
    side = text if dna else encode(text)
    signs = decode(side) if dna else text.lower()
    draw(side, signs)
    count = Counter(side)
    strong = count['G'] + count['C']
    print('\n  SIDE 1   ' + side)
    print('  SIDE 2   ' + other_side(side))
    print('  RUNGS    {}: {} with 2 bonds (A and T), {} with 3 bonds (G and C)'.format(
        len(side), len(side) - strong, strong))
    print('  BONDS    2 x {} + 3 x {} = {}'.format(
        len(side) - strong, strong, 2 * (len(side) - strong) + 3 * strong))
    print('  SIZE     {:.2f} nanometres long, {:.1f} twists'.format(
        STEP * len(side), len(side) / PER_TURN))
    if dna and signs.strip():
        print('  SPELLS   "{}", in the code made up here'.format(signs))
    elif not dna and is_dna(text.upper()):
        print('  NOTE     These are all DNA letters too. Type {} to use them as rungs.'.format(
            text.upper()))


# ---- X and Y

def show_parents():
    children = Counter('X' + given for _ in 'XX' for given in 'XY')
    print("""
  Your mother has XX, so she always gives an X.
  Your father has XY, so he gives an X or a Y.

                    FATHER gives X     FATHER gives Y
  MOTHER gives X    XX                 XY
  MOTHER gives X    XX                 XY
""")
    for child, count in children.items():
        print('  {}   1 x 1/2 = {} of 4 = {:.0%}, {}'.format(child, count, count / 4, CHILD[child]))
    print("""
  XX   one X is maternal, the other X is paternal
  XY   the X is maternal, the Y is paternal

  Some people are born with other sets, such as XXY or a single X.""")


def cross(mother, father):
    """The four equal chances for a gene on the X: (child, their genes)."""
    return [('XX', ''.join(sorted(m + father))) for m in mother] + [('XY', m) for m in mother]


def effect(genes):
    """What a hidden gene, n, does. One N is enough to cover it."""
    if 'N' not in genes:
        return 'shows it'
    return 'carries it, usually unseen' if 'n' in genes else 'does not have it'


def show_trait(mother, father):
    mother = ''.join(sorted(mother))
    if mother not in MOTHERS or father not in FATHERS:
        raise ValueError('Give the mother as NN, Nn or nn, and the father as N or n.')
    print("""
  A gene on the X. N is the usual gene. n is a hidden one, such as red-green color blindness.
  One N covers an n. A son has only one X, so nothing covers his.

  MOTHER   X{} X{}   {}
  FATHER   X{} Y    {}
""".format(mother[0], mother[1], effect(mother), father, effect(father)))
    chances = Counter(cross(mother, father))
    for (child, genes), count in chances.items():
        name = 'X{} X{}'.format(*genes) if child == 'XX' else 'X{} Y'.format(genes)
        print('  {:<7} {} of 4 = {:<4.0%} {}, {}'.format(
            name, count, count / 4, 'daughter' if child == 'XX' else 'son', effect(genes)))
    sons = [genes for child, genes in cross(mother, father) if child == 'XY']
    girls = [genes for child, genes in cross(mother, father) if child == 'XX']
    print('\n  Of the sons, {:.0%} show it. Of the daughters, {:.0%} show it.'.format(
        sum('N' not in genes for genes in sons) / 2, sum('N' not in genes for genes in girls) / 2))


# ---- the lines back

def x_givers(child, back):
    """How many ancestors that many generations back could have given this person's X."""
    mothers, fathers = (1, 1) if child == 'XX' else (1, 0)      # the parents who gave an X
    for _ in range(back - 1):
        mothers, fathers = mothers + fathers, mothers
    return mothers + fathers


def show_line():
    print("""
  WHAT                     FROM YOUR MOTHER       FROM YOUR FATHER
  22 ordinary pairs        one ladder of each     one ladder of each
  the X and Y pair         always an X            an X for XX, a Y for XY
  mitochondria, a small    all of it, almost      almost never
    loop of extra DNA        without exception

  MATERNAL LINE   mitochondria: you, your mother, her mother, her mother ...
  PATERNAL LINE   the Y: a son, his father, his father, his father ...

  How many of your ancestors could each part have come from?

  Back   ancestors   maternal line   paternal line   X of a son   X of a daughter""")
    for back in range(1, 7):
        print('  {:<7}{:<12}{:<16}{:<16}{:<13}{}'.format(
            back, 2 ** back, 1, 1, x_givers('XY', back), x_givers('XX', back)))
    print("""
  Ancestors double each time: 2, 4, 8, 16. The X follows the Fibonacci numbers: 1, 2, 3, 5, 8.
  Each number is the two before it added up, because a father can't pass his X to a son.""")


def play():
    print('Type a word, or DNA letters in capitals, to build a ladder.')
    print('Also: parents, trait Nn N, line, or q to stop.')
    while True:
        text = input('\nLadder: ').strip()
        low = text.lower()
        if low in ('', 'q'):
            return
        try:
            if low == 'parents':
                show_parents()
            elif low == 'line':
                show_line()
            elif low.split()[0] == 'trait' and len(low.split()) in (1, 3):
                show_trait(*(text.split()[1:] or ('Nn', 'N')))
            else:
                show(text)
        except ValueError as problem:
            print('  ' + str(problem))


def main():
    parser = argparse.ArgumentParser(description='Build a DNA ladder, and see who gives what.')
    parser.add_argument('text', nargs='*', help='a word, or DNA letters such as ATGGCA')
    parser.add_argument('--parents', action='store_true', help='XX and XY: who gives what')
    parser.add_argument('--trait', nargs=2, metavar=('MOTHER', 'FATHER'),
                        help='a gene on the X: the mother as NN, Nn or nn, the father as N or n')
    parser.add_argument('--line', action='store_true', help='the maternal and paternal lines')
    args = parser.parse_args()
    try:
        if args.parents:
            show_parents()
        elif args.trait:
            show_trait(*args.trait)
        elif args.line:
            show_line()
        elif args.text:
            show(' '.join(args.text))
        else:
            play()
    except ValueError as problem:
        raise SystemExit(str(problem))
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')


if __name__ == '__main__':
    main()
