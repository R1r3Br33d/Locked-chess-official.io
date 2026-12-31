"""Merkle Tree: join many fingerprints into one root that vouches for all of them.

    python merkle_tree.py crane lift laugh family              grow a tree from these words
    python merkle_tree.py crane lift laugh --prove lift        prove one leaf is in the tree
    python merkle_tree.py --seal                               seal every program and word list
    python merkle_tree.py --check                              see what has changed since then

    LEAF      the fingerprint of one item
    BRANCH    the fingerprint of the two fingerprints below it
    ROOT      the one fingerprint at the top

Change one letter anywhere and its leaf changes, so every branch above it changes, and so does
the root. Fingerprints are SHA-256. Here you see the first 8 of their 64 characters.

A seal is kept in your home folder. It shows that something changed, but not who changed it,
and anyone who can change the files can also make a new seal. Write the root down somewhere
else, then use --check with it to be sure.

Leaves and branches are hashed as in RFC 6962, the standard for web certificate logs.
"""
import argparse
import hashlib
import json
import re
from collections import namedtuple
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEAL_FILE = Path.home() / '.cube_quest_seal.json'
SEALED = ('*.py', '*.csv', 'english/*/*.txt', 'elemental_english/**/*.txt')
SHOWN = 8       # characters of a fingerprint to print

# item is the text of a leaf. A branch has a left and a right instead.
Node = namedtuple('Node', 'mark item left right')
Step = namedtuple('Step', 'side mark result')
Changes = namedtuple('Changes', 'changed missing new')


def leaf_mark(data):
    return hashlib.sha256(b'\x00' + data).digest()


def branch_mark(left, right):
    return hashlib.sha256(b'\x01' + left + right).digest()


def short(mark):
    return mark.hex()[:SHOWN]


def halfway(count):
    """How many leaves go on the left: the largest power of 2 below the count."""
    left = 1
    while left * 2 < count:
        left *= 2
    return left


def grow(marks, items):
    """Build a tree from leaf fingerprints, with a label for each."""
    if len(marks) == 1:
        return Node(marks[0], items[0], None, None)
    at = halfway(len(marks))
    left, right = grow(marks[:at], items[:at]), grow(marks[at:], items[at:])
    return Node(branch_mark(left.mark, right.mark), None, left, right)


def plant(items):
    return grow([leaf_mark(item.encode('utf-8')) for item in items], items)


def prove(node, at, count):
    """The fingerprints that lead from leaf number at up to the root."""
    if count == 1:
        return []
    half = halfway(count)
    if at < half:
        return prove(node.left, at, half) + [Step('right', node.right.mark, node.mark)]
    return prove(node.right, at - half, count - half) + [Step('left', node.left.mark, node.mark)]


def follow(mark, steps):
    """Work up from a leaf, using only the proof. A true proof ends at the root."""
    for step in steps:
        mark = (branch_mark(mark, step.mark) if step.side == 'right'
                else branch_mark(step.mark, mark))
    return mark


def draw(node, start='', branch='', kind='ROOT  '):
    print('{}{}{}{}{}'.format(start, branch, kind if node.left or not branch else 'LEAF  ',
                              short(node.mark), '  ' + node.item if node.item else ''))
    if node.left:
        start += {'': '', '├── ': '│   ', '└── ': '    '}[branch]
        draw(node.left, start, '├── ', 'BRANCH ')
        draw(node.right, start, '└── ', 'BRANCH ')


def show_tree(items):
    tree = plant(items)
    draw(tree)
    print('\nFull root: ' + tree.mark.hex())


def show_proof(items, item):
    if item not in items:
        raise ValueError('"{}" is not one of the leaves.'.format(item))
    tree = plant(items)
    steps = prove(tree, items.index(item), len(items))
    mark = leaf_mark(item.encode('utf-8'))
    print('PROOF that "{}" is in the tree\n'.format(item))
    print('  LEAF    {}  {}'.format(short(mark), item))
    for step in steps:
        mark = follow(mark, [step])
        print('  BRANCH  {}  made with {} on the {}'.format(
            short(mark), short(step.mark), step.side))
    print('\nIt ends at the root, so the proof holds.' if mark == tree.mark
          else '\nIt does not reach the root.')
    print('Fingerprints needed: {}. Leaves in the tree: {}.'.format(len(steps), len(items)))


def read_files():
    """The fingerprint of every program and word list, with its name mixed in."""
    paths = sorted({path for pattern in SEALED for path in HERE.glob(pattern)})
    return {path.relative_to(HERE).as_posix(): leaf_mark(
        path.relative_to(HERE).as_posix().encode('utf-8') + b'\x00' + path.read_bytes())
        for path in paths}


def root_of(files):
    names = sorted(files)
    return grow([files[name] for name in names], names).mark.hex()


def load_seal(path):
    """Read a seal as {file: fingerprint}, or None if there isn't one."""
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        files = {str(name): bytes.fromhex(mark) for name, mark in data['files'].items()}
        if not files or {len(mark) for mark in files.values()} != {32}:
            raise ValueError
        root = data['root']
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        raise ValueError('{} is not a seal I can read.'.format(path))
    if root_of(files) != root:
        raise ValueError('The seal in {} has been changed: its leaves no longer make its root.'
                         .format(path))
    return files


def compare(old, new):
    return Changes([n for n in old if n in new and old[n] != new[n]],
                   [n for n in old if n not in new], [n for n in new if n not in old])


def seal_status(path=SEAL_FILE):
    """One line about the seal, for the switchboard."""
    try:
        old = load_seal(path)
    except ValueError as problem:
        return str(problem)
    if old is None:
        return 'none yet'
    count = sum(map(len, compare(old, read_files())))
    return '{} file{} changed since the seal'.format(
        count, '' if count == 1 else 's') if count else 'nothing has changed'


def make_seal(path):
    before = load_seal(path)
    files = read_files()
    root = root_of(files)
    path.write_text(json.dumps({'root': root, 'files': {n: files[n].hex() for n in files}},
                               indent=1) + '\n', encoding='utf-8')
    print('Sealed {} files.\nRoot: {}'.format(len(files), root))
    if before:
        print('The old seal is gone. Its root was {}'.format(root_of(before)))
    print('Write the root down somewhere else, so you can check the seal itself.')


def check_seal(path, root=''):
    """Print what changed since the seal. Return True if nothing did."""
    old = load_seal(path)
    if old is None:
        raise ValueError('There is no seal yet. Make one with --seal.')
    if root and root.lower() != root_of(old):
        print('This is not the seal you wrote down. Its root is {}'.format(root_of(old)))
        return False
    now = read_files()
    changes = compare(old, now)
    print('Root when sealed: {}\nRoot now:         {}'.format(root_of(old), root_of(now)))
    for name, found in zip(Changes._fields, changes):
        for file in found:
            print('  {:<9}{}'.format(name, file))
    if any(changes):
        return False
    print('Nothing has changed in {} files.'.format(len(now)))
    return True


def play():
    print('Type some words to grow a tree, or q to quit.')
    try:
        while True:
            items = input('\nLeaves: ').split()
            if [item.lower() for item in items] == ['q']:
                return
            if items:
                show_tree(items)
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')


def main():
    parser = argparse.ArgumentParser(description='Join fingerprints into one root.')
    parser.add_argument('items', nargs='*', help='the leaves of the tree')
    parser.add_argument('--prove', metavar='LEAF', help='prove that one leaf is in the tree')
    parser.add_argument('--seal', action='store_true', help='seal every program and word list')
    parser.add_argument('--check', nargs='?', const='', metavar='ROOT',
                        help='see what changed since the seal, and compare a root you wrote down')
    parser.add_argument('--file', default=str(SEAL_FILE), type=Path,
                        help='where the seal is kept (default %(default)s)')
    args = parser.parse_args()
    if args.check and not re.fullmatch('[0-9a-fA-F]{64}', args.check):
        parser.error('a root is 64 characters, from 0 to 9 and a to f')
    if args.prove is not None and not args.items:
        parser.error('type the leaves first, such as: crane lift laugh --prove lift')
    try:
        if args.seal:
            make_seal(args.file)
        elif args.check is not None:
            if not check_seal(args.file, args.check):
                parser.exit(1)
        elif args.prove is not None:
            show_proof(args.items, args.prove)
        elif args.items:
            show_tree(args.items)
        else:
            play()
    except ValueError as problem:
        parser.exit(1, '{}\n'.format(problem))


if __name__ == '__main__':
    main()
