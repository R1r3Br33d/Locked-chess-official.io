"""Tree Page: puts every Mermaid diagram of this project into trees.html, one web page.

It also writes it_words.js: the word lists and rules that the page's A to Z letters need. The
letters themselves are in it_function.js, which follows it_function.py step for step.

    python tree_page.py            read the diagrams again and update trees.html
    python tree_page.py --check    only say whether trees.html is up to date

Open trees.html in a browser to use it. The page draws the diagrams itself, with the Mermaid
library, which it loads from the internet.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import it_function as it
import letter_faces as faces
import merkle_tree
import mood_furnace
import operations
import point_of_view as view
import polarity
import sentence_sorter as sorter
import word_bonds as bonds
import word_engine as engine

HERE = Path(__file__).resolve().parent
PAGE = HERE / 'trees.html'
WORDS = HERE / 'it_words.js'
SOURCES = (('TREES.md', ''), ('REASONING.md', 'Reasoning'), ('POLARITY.md', 'Polarity'),
           ('WORD_BONDS.md', 'Word bonds'))
CLUSTERS = {     # one for each face of the cube: the sections that belong together
    'Cube and chess': ('Whole system', 'Cube', 'Five block behaviors'),
    'Mind and logic': ('Mind: the 54 rules', 'Splinter questions', 'Quest circuit',
                       'Inquiry board', 'Reasoning', 'Polarity'),
    'Words': ('Grammar', 'English word types', 'Elemental English', 'Word bonds'),
    'Life': ('Traits and genes', 'Compass, cross and evolution'),
    'Elements': ('Ores, coins and levels', 'Operations', 'Mood Furnace', 'Elements on the cube'),
    'Machines': ('Commands', 'Atomic May', 'Repository files', 'Switchboard', 'Merkle tree',
                 'Casper corpus'),
}
START, END = '<script type="application/json" id="trees">', '</script>'
PARTS = re.compile(r'^```(\w*)\n(.*?)^```$|^(#+) ([^\n]+)$', re.M | re.S)


def slug(title):
    """GitHub's own link name for a heading, so links inside the text keep working."""
    return re.sub(r'[^\w\- ]', '', title.lower()).replace(' ', '-')


def read(name, group):
    """Every heading of one file that has a diagram: its title, level, text and diagrams."""
    text = (HERE / name).read_text(encoding='utf-8')
    found, now, at = [], None, 0
    for part in PARTS.finditer(text):
        if now:
            now['text'] += text[at:part.start()]
        at = part.end()
        if part.group(3) is None:
            if part.group(1) != 'mermaid':
                continue
            if now is None:
                sys.exit(f'{name} has a diagram before its first heading.')
            now['drawings'].append(part.group(2).rstrip())
        else:
            title = part.group(4).strip()
            now = {'id': slug((group + ' ' if group else '') + title), 'title': title,
                   'level': len(part.group(3)), 'file': name, 'text': '', 'drawings': []}
            found.append(now)
    if now:
        now['text'] += text[at:]
    for i, part in enumerate(found):
        # A heading without a drawing still names the group of the smaller headings under it.
        above = [other for other in found[:i] if other['level'] < part['level']]
        alone = above and above[-1]['level'] == 2 and not above[-1]['drawings']
        part['group'] = group or (above[-1]['title'] if alone else '')
        sections = [other['title'] for other in found[:i + 1] if other['level'] == 2]
        part['section'] = group or (sections or [part['title']])[-1]
        part['text'] = tidy(part['text'])
    kept = [part for part in found if part['drawings']]
    for part in kept:
        part['cluster'] = cluster(part['section'])
    return kept


def cluster(section):
    name = re.sub(r'^\d+ ', '', section)
    for title, members in CLUSTERS.items():
        if name in members:
            return title
    sys.exit(f'"{section}" is in no cluster. Add it to CLUSTERS in tree_page.py.')


def tidy(text):
    """Paragraphs only: tables, code and pictures stay in the file they came from."""
    blocks = (' '.join(block.split()) for block in re.split(r'\n\s*\n', text))
    return [block for block in blocks if block and not block.startswith(('|', '- ', '![', '<'))]


def trees():
    every = [part for name, group in SOURCES for part in read(name, group)]
    order = list(CLUSTERS)
    every.sort(key=lambda part: order.index(part['cluster']))       # keeps the order inside each
    names = [part['id'] for part in every]
    twice = {name for name in names if names.count(name) > 1}
    if twice:
        sys.exit('Two headings have the same link name: ' + ', '.join(sorted(twice)))
    return every


def fill(page, every):
    """The page with its data replaced. "<" is escaped, so no text can end the script early."""
    start = page.index(START) + len(START)
    lines = ',\n'.join(json.dumps(part, ensure_ascii=False).replace('<', '\\u003c')
                       for part in every)
    return page[:start] + '[\n' + lines + '\n]' + page[page.index(END, start):]


def letter_words():
    """it_words.js: every list and rule of it_function.py that is data, in the same order."""
    lists = {}
    for word, places in sorter.load().items():
        for place in places:
            lists.setdefault('/'.join(place), []).append(word)

    def parts(table):
        return {part: [[use.takes, use.makes] for use in uses] for part, (_, uses) in table.items()}

    data = {
        'lists': [[place, ' '.join(lists[place])] for place in sorted(lists)],
        'irregular': sorter.IRREGULAR, 'plurals': sorter.PLURALS,
        'contractions': sorter.CONTRACTIONS, 'endings': list(sorter.ENDINGS.items()),
        'isShort': sorter.IS_SHORT, 'hands': bonds.HANDS, 'past': bonds.PAST,
        'junctions': list(bonds.JUNCTIONS), 'prefixes': parts(engine.PREFIXES),
        'suffixes': parts(engine.SUFFIXES), 'latin': list(engine.LATIN),
        'roots': engine.roots(), 'stressed': engine.STRESSED, 'inFront': engine.IN_FRONT,
        'common': ' '.join(engine.ROOTS.values()).split(),
        'unchanged': engine.UNCHANGED, 'esAfterO': engine.ES_AFTER_O, 'hardCh': engine.HARD_CH,
        'odd': [[root, suffix, word] for (root, suffix), word in engine.ODD.items()],
        'tion': engine.TION, 'ive': engine.IVE, 'changes': engine.CHANGES,
        'patient': engine.PATIENT, 'tails': engine.TAILS, 'follows': engine.FOLLOWS,
        'clear': engine.CLEAR, 'clearFront': engine.CLEAR_FRONT,
        'leaves': {root: [leaf.text for leaf in grown.values()]
                   for root, grown in engine.leaves().items()},
        'people': view.PEOPLE, 'who': view.WHO, 'solo': view.SOLO, 'modals': view.MODALS,
        'senses': view.SENSES, 'pastCues': view.PAST_CUES, 'short': view.SHORT,
        'shortNot': view.NOT, 'flips': polarity.FLIPS, 'almost': polarity.ALMOST,
        'skips': sorted(polarity.SKIPS), 'hold': polarity.HOLD, 'subjects': polarity.SUBJECTS,
        'numbers': faces.NUMBER, 'groups': operations.GROUPS, 'shown': merkle_tree.SHOWN,
        'elements': {e.number: e.name for e in mood_furnace.load_elements()}, 'some': it.SOME,
        'most': it.MOST, 'longest': it.LONGEST,
        'functions': [[f.letter, f.name, f.takes, f.gives, f.does]
                      for f in it.FUNCTIONS.values()]}
    lines = ',\n'.join('{}: {}'.format(name, json.dumps(
        value, ensure_ascii=False, separators=(',', ':'),
        default=sorted)) for name, value in data.items())
    return ('// Written by tree_page.py from the Python programs. Run it again after a change.\n'
            'const IT_WORDS = {\n' + lines + '\n};\n'
            "if (typeof module !== 'undefined') module.exports = IT_WORDS;\n")


def main():
    parser = argparse.ArgumentParser(description='Put every Mermaid diagram into trees.html.')
    parser.add_argument('--check', action='store_true', help='only say if it is up to date')
    args = parser.parse_args()
    old = PAGE.read_text(encoding='utf-8')
    every = trees()
    new = fill(old, every)
    count = sum(len(part['drawings']) for part in every)
    words = letter_words()
    same = WORDS.exists() and WORDS.read_text(encoding='utf-8') == words
    if args.check:
        for page, fresh in ((PAGE, old == new), (WORDS, same)):
            print(f'  {page.name} is {"up to date" if fresh else "out of date"}.')
        sys.exit(not (old == new and same))
    if not same:
        WORDS.write_text(words, encoding='utf-8', newline='\n')
    if old != new:
        PAGE.write_text(new, encoding='utf-8', newline='\n')
    print(f'  {count} diagrams under {len(every)} headings are in trees.html.')


if __name__ == '__main__':
    main()
