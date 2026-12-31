"""Letter Faces: spell words on two faces of a cube, one letter to a square.

    python letter_faces.py                  see both faces, then type words or tags
    python letter_faces.py crane            spell a word in tags, and light up its squares
    python letter_faces.py c7 r8 a9 n4 e5   read tags back into a word

A tag is a letter and its number, such as c7. The numbers fall from a9 to i1, turn at j, and
climb from k1 to r8:

    first face     a letter's place in the alphabet plus its number is 10
    second face    a letter's place in the alphabet minus its number is 10
    j              the turn, place 10. It would be 0, and has 9 instead

Each letter has only one number, so a wrong number shows up as a mistake.
"""
import argparse
import re
from string import ascii_lowercase

# To place more letters, add another face below a blank line.
FACES = [[row.split() for row in face.split('\n')] for face in """\
i1 f4 c7
h2 e5 b8
g3 d6 a9

j9 m3 p6
k1 n4 q7
l2 o5 r8""".split('\n\n')]
NUMBER = {tag[0]: int(tag[1:]) for face in FACES for row in face for tag in row}
MISSING = [letter for letter in ascii_lowercase if letter not in NUMBER]


def draw(letters):
    """Both faces side by side, with only these letters shown."""
    for rows in zip(*FACES):
        print('  ' + '     '.join(' '.join(
            tag if tag[0] in letters else '. ' for tag in row) for row in rows).rstrip())


def show_faces():
    draw(NUMBER)
    print('\n  In order: ' + ' '.join('{}{}'.format(*pair) for pair in sorted(NUMBER.items())))
    if MISSING:
        print('  Not placed yet: ' + ' '.join(MISSING))


def spell(word):
    """Print a word in tags, with its total. Letters that have no square are marked ?."""
    letters = [letter for letter in word.lower() if letter.isalpha()]
    numbers = [NUMBER[letter] for letter in letters if letter in NUMBER]
    text = '{} = {}'.format(word, ' '.join(
        '{}{}'.format(letter, NUMBER.get(letter, '?')) for letter in letters))
    lost = sorted(set(letters) - set(NUMBER))
    if lost:
        text += '   not placed: ' + ' '.join(lost)
    else:
        text += '   total {}'.format(sum(numbers))
    print(text)


def read_tags(tags):
    """Print the word that some tags spell, and any number that doesn't match its letter."""
    print('{} = {}'.format(' '.join(tags), ''.join(tag[0] for tag in tags)))
    for tag in tags:
        if tag[0] not in NUMBER:
            print('  {}: {} is not placed yet.'.format(tag, tag[0]))
        elif tag[1:] != str(NUMBER[tag[0]]):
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
    show_faces()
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
    parser = argparse.ArgumentParser(description='Spell words on two faces of a cube.')
    parser.add_argument('text', nargs='*', help='words, or tags such as c7 r8 a9 n4 e5')
    args = parser.parse_args()
    if not args.text:
        play()
    elif not answer(' '.join(args.text)):
        parser.error('that has no letters in it')


if __name__ == '__main__':
    main()
