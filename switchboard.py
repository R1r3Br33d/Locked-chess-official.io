"""Switchboard: every program wired together, started from one place.

    python switchboard.py            see the board, then type a number to switch one on
    python switchboard.py --wires    see what flows between the programs

The programs are the components, and your purse is the board they plug into. Five of them put
ore in. The rest of the board spends it, turns it into something else, or is a tool.
"""
import argparse
import subprocess
import sys
from collections import namedtuple
from pathlib import Path

from cube_quest import CLASSES, FLAKES, ORES, PURSE_FILE, Purse, count_leaves
from merkle_tree import seal_status
from mood_furnace import progress, whole_sets
from word_engine import leaves
from word_garden import Tree, cost

HERE = Path(__file__).resolve().parent

# purse says whether the program reads or writes the purse.
Component = namedtuple('Component', 'group name file purse does')
COMPONENTS = (
    Component('EARN ORE', 'Cube Quest', 'cube_quest.py', True, 'solve chess quests'),
    Component('EARN ORE', 'Inquiry Board', 'inquiry_board.py', True, 'assemble an LED light'),
    Component('EARN ORE', 'Operations', 'operations.py', True, 'solve five sums'),
    Component('EARN ORE', 'Rawling Mates', 'rawling_mates.py', True, 'match flakes that make 1'),
    Component('EARN ORE', 'Word Class', 'word_class.py', True, 'name the class of a word'),
    Component('GROW', 'Mood Furnace', 'mood_furnace.py', True, 'smelt elements into moods'),
    Component('GROW', 'Word Garden', 'word_garden.py', True, 'grow word trees from ore'),
    Component('TOOLS', 'Chess Pillars', 'chess_pillars.py', False, 'stack the pieces of the cube'),
    Component('TOOLS', 'DNA Ladder', 'dna_ladder.py', False, 'build rungs, X and Y'),
    Component('TOOLS', 'It Function', 'it_function.py', False, 'wire 26 letters to a sentence'),
    Component('TOOLS', 'Letter Faces', 'letter_faces.py', False, 'spell words on the cube'),
    Component('TOOLS', 'Logic Gates', 'logic_gates.py', False, 'test a thought or an argument'),
    Component('TOOLS', 'Merkle Tree', 'merkle_tree.py', False, 'join fingerprints into a root'),
    Component('TOOLS', 'Point of View', 'point_of_view.py', False, 'tell it as I, you or she'),
    Component('TOOLS', 'Polarity', 'polarity.py', False, 'find what is plus or minus'),
    Component('TOOLS', 'Sentence Sorter', 'sentence_sorter.py', False, 'sort who, what and when'),
    Component('TOOLS', 'String Define', 'string_define.py', False, 'say what any string is'),
    Component('TOOLS', 'Word Bonds', 'word_bonds.py', False, 'bond the words of a sentence'),
    Component('TOOLS', 'Word Engine', 'word_engine.py', False, 'build and split words'))

# What flows along each wire: (from, what, to).
WIRES = (
    ('Cube Quest', 'ore', 'Purse'),
    ('Inquiry Board', 'ore', 'Purse'),
    ('Operations', 'ore', 'Purse'),
    ('Rawling Mates', 'ore', 'Purse'),
    ('Word Class', 'ore', 'Purse'),
    ('Purse', 'ore', 'Cube Quest'),
    ('Cube Quest', 'trait coins, levels and genes', 'Purse'),
    ('Purse', 'ore', 'Word Garden'),
    ('Word Garden', 'leaves and trait coins', 'Purse'),
    ('Mood Furnace', 'mood coins, blobs and lithium', 'Purse'),
    ('Purse', 'lithium, to run the timer faster', 'Mood Furnace'),
    ('Operations', 'sums', 'Mood Furnace'),
    ('Sentence Sorter', 'word lists', 'String Define'),
    ('Sentence Sorter', 'labelled words', 'Point of View'),
    ('Word Bonds', 'verbs', 'Point of View'),
    ('Word Engine', 'spelling', 'Point of View'),
    ('Sentence Sorter', 'labelled words', 'Word Bonds'),
    ('Point of View', '1st, 2nd or 3rd person', 'String Define'),
    ('Word Class', 'classes', 'String Define'),
    ('Word Engine', 'word parts', 'String Define'),
    ('Word Bonds', 'clauses, junctions and charge', 'String Define'),
    ('Letter Faces', 'letter numbers', 'String Define'),
    ('Polarity', 'plus or minus', 'String Define'),
    ('Sentence Sorter', 'labelled words', 'Polarity'),
    ('Word Bonds', 'verbs', 'Polarity'),
    ('Word Engine', 'word parts', 'Polarity'),
    ('Logic Gates', 'gates and charts', 'Polarity'),
    ('Sentence Sorter', 'labelled words', 'It Function'),
    ('Polarity', 'plus or minus', 'It Function'),
    ('Point of View', 'I, you and they', 'It Function'),
    ('Word Bonds', 'verbs and junctions', 'It Function'),
    ('Word Engine', 'roots and spelling', 'It Function'),
    ('Letter Faces', 'letter numbers', 'It Function'),
    ('Operations', 'numbers in words', 'It Function'),
    ('Mood Furnace', 'the elements', 'It Function'),
    ('Merkle Tree', 'fingerprints', 'It Function'),
    ('Logic Gates', 'charts', 'It Function'),
    ('Sentence Sorter', 'word lists', 'Word Engine'),
    ('Sentence Sorter', 'word lists', 'Word Class'),
    ('Word Engine', 'word parts', 'Word Class'),
    ('Word Engine', 'trees', 'Word Garden'))


def counted(count, thing):
    return '{} {}{}'.format(count, thing, '' if count == 1 else 's')


def signal(component, purse):
    """What is waiting for you in one component."""
    sunk = {'Cube Quest': ORES, 'Rawling Mates': FLAKES, 'Word Class': CLASSES}
    waiting = []
    if component.name in sunk:
        lift = sum(purse.sunk[name] > 0 for name in sunk[component.name])
        waiting += [str(lift) + ' to lift'] if lift else []
    if component.name == 'Cube Quest' and purse.ready():
        waiting.append(counted(len(purse.ready()), 'coin') + ' to choose from')
    if component.name == 'Mood Furnace':
        if purse.crafts['lithium']:
            waiting.append('{} lithium to burn'.format(purse.crafts['lithium']))
        waiting.append(counted(whole_sets(purse), 'full set') + ' to craft' if whole_sets(purse)
                       else 'full set at ' + progress(purse))
    if component.name == 'Word Garden':
        waiting.append('a leaf can grow' if can_grow(purse) else 'needs more ore')
    return ', '.join(waiting)


def can_grow(purse):
    for root in leaves():
        tree = Tree(root, purse.garden)
        if any(not cost(tree.needs(leaf)) - purse.ores for leaf in tree.ready()):
            return True
    return False


def show_board(purse):
    purse.load()
    print('\nSWITCHBOARD')
    group = None
    for number, part in enumerate(COMPONENTS, 1):
        if part.group != group:
            group = part.group
            print('\n  ' + group)
        print('  {:>2}  {:<17}{:<31}{}'.format(
            number, part.name, part.does, signal(part, purse)).rstrip())
    print('\n  PURSE  {} ore, {}, {}, {}'.format(
        sum(purse.ores.values()), counted(sum(purse.coins.values()), 'trait coin'),
        counted(sum(purse.moods.values()), 'mood coin'), count_leaves(purse.garden)))
    print('  SEAL   ' + seal_status())


def show_wires():
    wide = max(len(source) for source, _, _ in WIRES)
    for source, what, target in WIRES:
        print('  {}  ──  {}  ──>  {}'.format(source.ljust(wide), what, target))


def switch_on(component, purse):
    """Run a program with the same purse, and come back when it ends."""
    print('\n--- {} is on ---\n'.format(component.name), flush=True)
    command = [sys.executable, str(HERE / component.file)]
    if component.purse:
        command += ['--purse', str(purse.path)]
    try:
        subprocess.call(command)
    except KeyboardInterrupt:       # the program heard it too, and has stopped
        print()
    print('\n--- {} is off ---'.format(component.name))


def main():
    parser = argparse.ArgumentParser(description='Start any program from one board.')
    parser.add_argument('--wires', action='store_true', help='show what flows between programs')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that all the programs share (default %(default)s)')
    args = parser.parse_args()
    if args.wires:
        show_wires()
        return
    purse = Purse(args.purse)
    show_board(purse)
    try:
        while True:
            answer = input('\nType a number, board, wires, or q to quit: ').strip().lower()
            if answer == 'q':
                return
            if answer == 'wires':
                show_wires()
            elif answer in [str(n) for n in range(1, len(COMPONENTS) + 1)]:
                switch_on(COMPONENTS[int(answer) - 1], purse)
                show_board(purse)
            elif answer == 'board':
                show_board(purse)
            elif answer:
                print('Type a number from 1 to {}.'.format(len(COMPONENTS)))
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')


if __name__ == '__main__':
    main()
