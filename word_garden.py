"""Word Garden: grow word trees from raw material.

    python word_garden.py                    see your garden, then type what to grow
    python word_garden.py --grow help        grow the next leaf on the "help" tree
    python word_garden.py --grow unhelpful   grow one leaf you choose
    python word_garden.py --look help        see what has grown on a tree and what is next
    python word_garden.py --costs            see what each part of a tree is made of

The raw material is the ore you earn in cube_quest.py and rawling_mates.py. The trees come from
word_engine.py. Your purse keeps both. A full tree drops a trait coin, always of the trait you
have the fewest coins of. The coin is a bonus: smelting one yourself takes less ore than growing
a tree.
"""
import argparse
from collections import Counter

import word_engine as words
from cube_quest import METALS, ORES, PURSE_FILE, TRAITS, Purse, count_leaves

# Each part of a tree, the ore it is made of, and why. The reasons follow the cube's faces.
MATERIAL = (
    ('ROOTS', 'silver', 'each kind of word it starts as', 'Why, the face that points down'),
    ('TRUNK', 'tungsten', 'the root word', 'How, the strongest metal'),
    ('BRANCH', 'titanium', 'each kind of word it grows into', 'Where, the way it grows'),
    ('TWIGS', 'mercury', 'each prefix or suffix', 'When, before or after the root'),
    ('LEAF', 'gold', 'each finished word', 'Who, the face that points up'),
    ('VEINS', 'nickel', 'the parts inside each leaf', 'What, the meaning it carries'))
ORE = {part: ore for part, ore, _, _ in MATERIAL}
BLOCK_CELLS = ('Behavior', 'Warning', 'Response')     # quests asked only in --blocks rounds
GROWN, READY, WAITING = '●', '○', '·'


class Tree:
    """One word tree, and how much of it has grown in a garden."""

    def __init__(self, root, garden):
        self.root, self.words = root, words.leaves()[root]
        self.trunk = words.Split((), root, ())
        grown = words.grow_tree(root)
        self.before = {leaf: old for old, new in grown.items() for leaf in new}
        self.order = [leaf for leaf in grown if leaf != self.trunk]     # shortest first
        self.grown = {leaf for leaf in self.order if self.text(leaf) in garden}

    def text(self, leaf):
        return self.words[leaf].text

    def ready(self):
        """The leaves that can grow next, because what they grow from is already there."""
        return [leaf for leaf in self.order if leaf not in self.grown
                and self.before[leaf] in self.grown | {self.trunk}]

    def full(self):
        return len(self.grown) == len(self.order)

    def needs(self, leaf):
        """What growing this leaf takes, as (part, what it is, how much ore)."""
        needs = []
        if not self.grown:
            kinds = words.roots()[self.root] - {words.PIECE}
            needs += [('ROOTS', words.kinds_text(kinds) or 'a word piece', len(kinds) or 1),
                      ('TRUNK', self.root, 1)]
        before = self.before[leaf]
        kind = words.main_kind(self.words[leaf])
        if before == self.trunk and not any(
                self.before[old] == self.trunk and words.main_kind(self.words[old]) == kind
                for old in self.grown):
            needs.append(('BRANCH', kind, 1))
        twigs = words.twig(leaf, before)
        return needs + [('TWIGS', twigs, len(twigs.split())), ('LEAF', self.text(leaf), 1),
                        ('VEINS', ' + '.join(leaf.prefixes + (self.root,) + leaf.suffixes), 1)]


def cost(needs):
    ores = Counter()
    for part, _, amount in needs:
        ores[ORE[part]] += amount
    return ores


def ore_text(ores):
    return ', '.join('{} {}'.format(ores[metal], metal) for metal in METALS if ores[metal])


def progress(tree):
    return '{} of {}'.format(len(tree.grown), count_leaves(tree.order))


def find(word, garden):
    """The tree a word is on, and its leaf. The leaf is None if the word is the trunk."""
    trees = words.leaves()
    if word in trees:
        return Tree(word, garden), None
    root = words.take_apart(word)[0].root if word.isalpha() else None
    if root not in trees:
        raise ValueError('I have no tree for "{}". Type trees to see the biggest ones.'.format(
            word))
    tree = Tree(root, garden)
    for leaf in tree.order:
        if tree.text(leaf) == word:
            return tree, leaf
    raise ValueError('"{}" is not a leaf on my list. Look at the {} tree to see its leaves.'
                     .format(word, root))


def grow(purse, word):
    """Spend ore to grow one leaf. A full tree drops a trait coin."""
    purse.load()    # a game may have earned or spent ore
    tree, leaf = find(word, purse.garden)
    if tree.full():
        print('The {} tree is full: {}.'.format(tree.root, progress(tree)))
        return
    if leaf in tree.grown:
        print('{} has already grown.'.format(word))
        return
    leaf = leaf or tree.ready()[0]
    if leaf not in tree.ready():
        first = tree.text(tree.before[leaf])
        print('{} grows from {}, so grow {} first.'.format(word, first, first))
        return
    needs = tree.needs(leaf)
    ores = cost(needs)
    short = ores - purse.ores
    if short:
        print('{} takes {}. You still need {}.'.format(
            tree.text(leaf), ore_text(ores), ore_text(short)))
        print('Solve these quests in cube_quest.py to earn it:')
        for metal in METALS:
            if short[metal]:
                print('  {:<9}{}'.format(metal, ', '.join(
                    cell + (' (with --blocks)' if cell in BLOCK_CELLS else '')
                    for cell, paid in ORES.items() if metal in paid)))
        print('Or match flakes in rawling_mates.py, which pays the ore you have least of.')
        return
    purse.ores.subtract(ores)
    purse.garden.add(tree.text(leaf))
    tree.grown.add(leaf)
    coin = min(TRAITS, key=lambda trait: purse.coins[trait]) if tree.full() else None
    if coin:
        purse.coins[coin] += 1
    purse.write()
    wide = max(len(what) for _, what, _ in needs) + 2
    for part, what, amount in needs:
        print('  {:<8}{}{} {}'.format(part, what.ljust(wide), amount, ORE[part]))
    print('{} has grown. The {} tree has {}.'.format(
        tree.text(leaf), tree.root, progress(tree)))
    if coin:
        print('The tree is full, so it drops 1 {} coin. It can {}.'.format(coin, TRAITS[coin]))
    print(ores_left(purse))


def ores_left(purse):
    return 'Ore left: ' + (ore_text(purse.ores) or 'none')


def look(purse, word):
    purse.load()
    tree = find(word, purse.garden)[0]
    ready = {tree.text(leaf): leaf for leaf in tree.ready()}
    grown = {tree.text(leaf) for leaf in tree.grown}
    print('The {} tree has {}.'.format(tree.root, progress(tree)))
    lines = words.tree_lines(tree.root)
    wide = [max(len(line[n]) for line in lines) + 2 for n in range(2)]
    for picture, text, _, _ in lines:
        mark = GROWN if text in grown else READY if text in ready else WAITING if text else ''
        price = ore_text(cost(tree.needs(ready[text]))) if text in ready else ''
        print('{}{:<2}{}{}'.format(
            picture.ljust(wide[0]), mark, text.ljust(wide[1]), price).rstrip())
    print('{} grown   {} can grow next   {} waits for the leaf before it'.format(
        GROWN, READY, WAITING))


def show_garden(purse):
    purse.load()
    trees = [Tree(root, purse.garden) for root in words.leaves()]
    started = sorted((tree for tree in trees if tree.grown),
                     key=lambda tree: (-len(tree.grown) / len(tree.order), tree.root))
    print('YOUR GARDEN: {} of {:,} leaves, {} of {} trees started, {} full'.format(
        sum(len(tree.grown) for tree in trees), sum(len(tree.order) for tree in trees),
        len(started), len(trees), sum(tree.full() for tree in trees)))
    for tree in started:
        print('  {:<12}{:<14}{}'.format(tree.root, progress(tree), GROWN * len(tree.grown)
                                        + READY * (len(tree.order) - len(tree.grown))))
    if not started:
        print('  Nothing has grown yet. Try: grow help')
    print(ores_left(purse))


def show_costs():
    print('{:<8}{:<12}{:<34}{}'.format('PART', 'ORE', 'ONE ORE FOR', 'WHY THIS METAL'))
    for part, ore, what, why in MATERIAL:
        print('{:<8}{:<12}{:<34}{}'.format(part, ore, what, why))
    print('\nRoots, trunk and branches are paid for once. After that, each leaf takes its twigs, '
          'the leaf\nand its veins. A full tree drops 1 trait coin.')


def talk(purse):
    show_garden(purse)
    print('\nType grow and a word, look and a word, garden, trees, costs, or q to quit.')
    try:
        while True:
            verb, _, word = input('\nGarden: ').strip().lower().partition(' ')
            word = word.strip()
            try:
                if verb == 'q':
                    return
                if verb in ('grow', 'look') and word:
                    (grow if verb == 'grow' else look)(purse, word)
                elif verb == 'garden':
                    show_garden(purse)
                elif verb == 'trees':
                    words.show_forest()
                elif verb == 'costs':
                    show_costs()
                elif verb:
                    print('Type grow help, look help, garden, trees, costs or q.')
            except ValueError as problem:
                print(problem)
    except (EOFError, KeyboardInterrupt):
        print('\nStopped. Your garden is saved.')


def main():
    parser = argparse.ArgumentParser(description='Grow word trees from ore.')
    parser.add_argument('--grow', metavar='WORD',
                        help='grow the next leaf on a tree, or one leaf you name')
    parser.add_argument('--look', metavar='WORD', help='see one tree in your garden')
    parser.add_argument('--costs', action='store_true', help='show what each part is made of')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that keeps your ore and garden (default %(default)s)')
    args = parser.parse_args()
    if args.costs:
        show_costs()
        return
    purse = Purse(args.purse)
    try:
        if args.grow:
            grow(purse, args.grow.strip().lower())
        elif args.look:
            look(purse, args.look.strip().lower())
        else:
            talk(purse)
    except ValueError as problem:
        parser.exit(1, '{}\n'.format(problem))


if __name__ == '__main__':
    main()
