"""Letter Faces: spell words on the 26 outside pieces of a cube, one letter to a piece.

    python letter_faces.py                  see every letter, then type words or tags
    python letter_faces.py crane            spell a word in tags, and light up its pieces
    python letter_faces.py c7 r8 a9 n4 e5   read tags back into a word

A tag is a letter and its number, such as c7. The numbers fall from a9 to i1, turn at j, climb
from k1 to r8, turn again at s, and climb from t1 to z7:

    first face      a letter's place in the alphabet plus its number is 10
    second face     a letter's place in the alphabet minus its number is 10
    middle layer    a letter's place in the alphabet minus its number is 19
    j and s         the turns, places 10 and 19. They would be 0, and have 9 instead

The middle layer has only 8 letters, because the piece at its centre is the hidden core.

Each letter has only one number, so a wrong number shows up as a mistake.
"""
import argparse
import re

CORE = '--'   # the hidden piece in the middle of the cube, which has no letter
LAYERS = [('first face', [['i1', 'f4', 'c7'],
                          ['h2', 'e5', 'b8'],
                          ['g3', 'd6', 'a9']]),
          ('middle layer', [['s9', 'v3', 'x5'],
                            ['t1', CORE, 'y6'],
                            ['u2', 'w4', 'z7']]),
          ('second face', [['j9', 'm3', 'p6'],
                           ['k1', 'n4', 'q7'],
                           ['l2', 'o5', 'r8']])]
NUMBER = {tag[0]: int(tag[1]) for _, rows in LAYERS for row in rows for tag in row if tag != CORE}


def draw(letters):
    """The three layers side by side, front to back, with only these letters shown."""
    def show(tag):
        return '  ' if tag == CORE else tag if tag[0] in letters else '. '
    print('  ' + ''.join(name.ljust(16) for name, _ in LAYERS).rstrip())
    for rows in zip(*(rows for _, rows in LAYERS)):
        print('  ' + ''.join(' '.join(map(show, row)).ljust(16) for row in rows).rstrip())


def show_layers():
    draw(NUMBER)
    print('\n  In order: ' + ' '.join('{}{}'.format(*pair) for pair in sorted(NUMBER.items())))


def spell(word):
    """Print a word in tags, with its total. Letters outside a to z are marked ?."""
    letters = [letter for letter in word.lower() if letter.isalpha()]
    numbers = [NUMBER[letter] for letter in letters if letter in NUMBER]
    text = '{} = {}'.format(word, ' '.join(
        '{}{}'.format(letter, NUMBER.get(letter, '?')) for letter in letters))
    lost = sorted(set(letters) - set(NUMBER))
    if lost:
        text += '   not on the cube: ' + ' '.join(lost)
    else:
        text += '   total {}'.format(sum(numbers))
    print(text)


def read_tags(tags):
    """Print the word that some tags spell, and any number that doesn't match its letter."""
    print('{} = {}'.format(' '.join(tags), ''.join(tag[0] for tag in tags)))
    for tag in tags:
        if tag[1:] != str(NUMBER[tag[0]]):
            print('  {}: {} goes with {}.'.format(tag, tag[0], NUMBER[tag[0]]))


def answer(text):
    """Spell words, or read tags. Returns False if there is nothing to work with."""
    parts = re.split(r'[\s,]+', text.strip())
    if all(re.fullmatch('[a-z][0-9]+', part.lower()) for part in parts):
        parts = [part.lower() for part in parts]
        read_tags(parts)
        letters = {part[0] for part in parts}
    else:
        parts = [part for part in parts if any(letter.isalpha() for letter in part)]
        for part in parts:
            spell(part)
        letters = set(''.join(parts).lower())
    if letters & set(NUMBER):
        print()
        draw(letters)
    return bool(parts)


def play():
    show_layers()
    try:
        while True:
            text = input('\nType a word, or tags such as c7 r8, or q to quit: ').strip()
            if text.lower() == 'q':
                return
            if text and not answer(text):
                print('That has no letters in it.')
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')


def main():
    parser = argparse.ArgumentParser(description='Spell words on the pieces of a cube.')
    parser.add_argument('text', nargs='*', help='words, or tags such as c7 r8 a9 n4 e5')
    args = parser.parse_args()
    if not args.text:
        play()
    elif not answer(' '.join(args.text)):
        parser.error('that has no letters in it')


if __name__ == '__main__':
    main()
