"""Chess Pillars: the pieces of the cube, stacked in nine pillars of three.

    python chess_pillars.py            see all nine, then type a pillar or a piece
    python chess_pillars.py north      look at one pillar
    python chess_pillars.py N5         find the pillar that a piece stands in
    python chess_pillars.py rook       find every pillar with a rook in it

The pillars stand on the Down face and hold up the Up face:

    4 corners           pawn, knight, pawn         5 points each
    north and west      knight, rook, knight      11 points each
    east and south      knight, bishop, knight     9 points each
    center              king, core, queen          9 points

Points are the usual chess ones. The king has none, because a game can't go on without it.
"""
import argparse
import re

# From the back of the cube to the front, west to east. Pieces go from top to bottom.
PILLARS = {name: pieces.split() for name, pieces in (
    ('north-west', 'P1 N5 P7'), ('north', 'N1 R2 N12'), ('north-east', 'P2 N6 P8'),
    ('west', 'N2 R1 N10'), ('center', 'K core Q'), ('east', 'N3 B1 N11'),
    ('south-west', 'P3 N7 P5'), ('south', 'N4 B2 N9'), ('south-east', 'P4 N8 P6'))}
KINDS = {'P': ('pawn', 1), 'N': ('knight', 3), 'B': ('bishop', 3), 'R': ('rook', 5),
         'Q': ('queen', 9), 'K': ('king', 0), 'c': ('core', 0)}
SHORT = {''.join(word[0] for word in name.split('-')): name for name in PILLARS}


def kind(piece):
    return KINDS[piece[0]][0]


def points(name):
    return sum(KINDS[piece[0]][1] for piece in PILLARS[name])


def squares(name, level):
    """The squares a piece shows. Level 0 is the top. The core is hidden, so it shows none."""
    south, east = divmod(list(PILLARS).index(name), 3)
    found = []
    if level == 0:
        found.append('Up {}'.format(east * 3 + south + 1))
    if level == 2:
        found.append('Down {}'.format(east * 3 + 3 - south))
    if south == 0:
        found.append('North {}'.format(east * 3 + 3 - level))
    if south == 2:
        found.append('South {}'.format(east * 3 + level + 1))
    if east == 0:
        found.append('West {}'.format((2 - level) * 3 + south + 1))
    if east == 2:
        found.append('East {}'.format(level * 3 + south + 1))
    return found


def show_all():
    names = list(PILLARS)
    for start in range(0, 9, 3):
        row = names[start:start + 3]
        lines = [row, ['=' * 12] * 3]
        lines += [['  |{:^6}|'.format(piece) for piece in level]
                  for level in zip(*(PILLARS[name] for name in row))]
        lines += [['=' * 12] * 3, ['{} points'.format(points(name)) for name in row]]
        for line in lines:
            print('  ' + ''.join(text.ljust(15) for text in line).rstrip())
        print()
    print('  P pawn, N knight, B bishop, R rook, Q queen, K king. All nine: {} points.'.format(
        sum(map(points, PILLARS))))


def show_pillar(name):
    print('{}, {} points'.format(name.capitalize(), points(name)))
    print('  ' + '=' * 12)
    for level, piece in enumerate(PILLARS[name]):
        print('    |{:^6}|     {:<8}{}'.format(
            piece, kind(piece), ', '.join(squares(name, level)) or 'hidden inside'))
    print('  ' + '=' * 12)


def find(text):
    """The pillars that some text names, by place, piece or kind of piece."""
    text = re.sub(r'[\s_-]+', '-', text.strip().lower())
    place = SHORT.get(text.replace('-', ''), text)
    return [name for name, pieces in PILLARS.items()
            if place in (name, name.replace('-', ''))
            or any(text in (piece.lower(), kind(piece), kind(piece) + 's') for piece in pieces)]


def play():
    show_all()
    try:
        while True:
            text = input('\nType a pillar, such as north, a piece, such as N5 or rook, '
                         'or q to quit: ').strip()
            if text.lower() == 'q':
                return
            if text and not answer(text):
                print('There is no pillar or piece called that.')
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')


def answer(text):
    """Show every pillar that matches. Returns False if there are none."""
    names = find(text)
    for name in names:
        print()
        show_pillar(name)
    return bool(names)


def main():
    parser = argparse.ArgumentParser(description='See the chess pieces of the cube as pillars.')
    parser.add_argument('name', nargs='*', help='a pillar, such as north, or a piece, such as N5')
    args = parser.parse_args()
    if not args.name:
        play()
    elif not answer(' '.join(args.name)):
        parser.error('there is no pillar or piece called ' + ' '.join(args.name))


if __name__ == '__main__':
    main()
