"""It Function: 26 functions, A to Z. Each one does one thing to "it" and passes it on.

    python it_function.py "F > Q" "The king moved."    flip it, then ask it
    python it_function.py --table                      the 26 functions
    python it_function.py --wires                      which letters can be wired together
    python it_function.py --chart "F > Q"              the wiring as a Mermaid flowchart
    python it_function.py                              type it, then wire letters to it

"It" is whatever you type. A wire (>) carries what comes out of one function into the next. There
are three kinds of thing on a wire: a sentence, words or a number. A wire fits when the next
letter takes what the last one gives. A sentence also fits where words are wanted.
"""
import argparse
import re
from collections import namedtuple

import letter_faces as faces
import polarity
import sentence_sorter as sorter
import word_engine as engine
from logic_gates import Chart
from merkle_tree import leaf_mark, short
from mood_furnace import load_elements
from operations import in_words
from point_of_view import MODALS, NOT_SURE, SOLO, Story
from word_bonds import JUNCTIONS, PAST, base_verb

SENTENCE, WORDS, NUMBER, ANYTHING, SEAL = 'sentence', 'words', 'number', 'anything', 'seal'
Function = namedtuple('Function', 'letter name takes gives does run')
LISTS = sorter.Sorter()
SOME = {'nobody': 'somebody', 'nothing': 'something', 'nowhere': 'somewhere'}
MOST = 26                 # functions on one wiring
LONGEST = 2000            # letters in it


# ---- tools the functions share

def in_kind(kind):
    """A function that keeps the words of one kind."""
    return lambda it: [word.text for word in label(it) if word.type == kind]


def write(words):
    """Words and marks back into a sentence, with a capital at the front."""
    text = re.sub(r'\s+([.,!?;:])', r'\1', ' '.join(words))
    return text[:1].upper() + text[1:]


def lowered(word):
    """The first word of a sentence, as it looks further in. I and names keep their capital."""
    low = word.text.lower()
    return low if low != 'i' and low in sorter.load() else word.text


def label(it):
    """The labelled words. After I or she, a word that could be a noun is a verb: I sleep."""
    words = LISTS.label(it)
    for i, word in enumerate(words):
        at = i + 1
        while at < len(words) and words[at].type == 'adverbs':
            at += 1
        if (word.group == 'subject' or word.text.lower() in ('you', 'it')) and at < len(words) and (
                words[at].type in NOT_SURE and not any(w.type == 'verbs' for w in words)):
            words[at] = words[at]._replace(type='verbs', group='action')
    return words


def statement(it, letter):
    """The labelled words of one plain statement, and where its first verb is."""
    words = label(it)
    if len(polarity.clauses(it)) != 1 or words[-1].text == '?':
        raise ValueError('{} works on one plain statement, such as: The king moved.'.format(letter))
    at = next((i for i, word in enumerate(words) if word.type == 'verbs'), None)
    first = words[0]
    if not at or first.type in ('adverbs', 'prepositions', 'conjunctions', 'mark'):
        raise ValueError('{} needs a sentence that starts with its subject and has a verb.'.format(
            letter))
    return words, at


def helps(words, at):
    """Whether the verb at this place can take "not" or lead a question by itself."""
    low = words[at].text.lower()
    later = any(word.type == 'verbs' for word in words[at + 1:])
    return (words[at].group == 'being' or low in MODALS
            or low in ('have', 'has', 'had', 'do', 'does', 'did') and later)


def plain(word):
    """(the helper a verb needs, its dictionary form): moved is did + move."""
    low = word.text.lower()
    known = [form for form, kinds in sorter.bases(low) if 'verbs' in kinds and any(
        kind == 'verbs' for kind, _ in LISTS.words.get(form, []))]
    split = engine.take_apart(low)[0]
    if not known and re.search('..ie[ds]$', low) and len(low) > 4:
        known = [low[:-3] + 'y']
    elif not known and split.suffixes in (('s',), ('ed',)):
        known = [split.root]
    base = base_verb(word) or (known + [low])[0]
    if base == low:
        return 'do', low
    if low in PAST or low.endswith('ed') or low in ('had', 'did'):
        return 'did', base
    return ('does' if low.endswith('s') else 'did'), base


def with_helper(helper, base):
    """The opposite of plain: did + move is moved."""
    if helper == 'does':
        return {'have': 'has', 'do': 'does'}.get(base) or engine.add_suffix(base, 's')[0]
    if helper == 'did':
        back = {verb: past for past, verb in reversed(list(PAST.items()))}
        return {'have': 'had', 'do': 'did'}.get(base) or back.get(base) or (
            base if base in engine.UNCHANGED else engine.add_suffix(base, 'ed')[0])
    return base


# ---- the functions

def flip(it):
    """Put one NOT into a statement, or take its only NOT out."""
    words, at = statement(it, 'F')
    clause = polarity.clauses(it)[0]
    turned, texts = polarity.flips(clause), [word.text for word in words]
    if len(turned) > 1:
        raise ValueError('F can take out one flip, and this has {}: {}.'.format(
            len(turned), ', '.join(turned)))
    if turned:
        lows = [text.lower() for text in texts]
        spot = lows.index(turned[0])
        if turned[0] in SOME:
            texts[spot] = SOME[turned[0]]
        elif turned[0] == 'never':
            del texts[spot]
        elif turned[0] == 'not':
            before, after = lows[spot - 1], words[spot + 1:]
            verb = next((i for i, word in enumerate(words) if i > spot and word.type == 'verbs'),
                        None)
            if before in ('do', 'does', 'did') and verb is not None and after:
                texts[verb] = with_helper(before, lows[verb])
                del texts[spot - 1:spot + 1]
            else:
                del texts[spot]
        else:
            raise ValueError('F does not know how to take "{}" out.'.format(turned[0]))
        return write(texts)
    if helps(words, at):
        return write(texts[:at + 1] + ['not'] + texts[at + 1:])
    helper, base = plain(words[at])
    return write(texts[:at] + [helper, 'not', base] + texts[at + 1:])


def ask(it):
    """Turn a statement into a question: the helper goes to the front."""
    words, at = statement(it, 'Q')
    texts = [lowered(words[0])] + [word.text for word in words[1:]]
    while words[-1].type == 'mark':
        words, texts = words[:-1], texts[:-1]
    if helps(words, at):
        front = [texts[at]] + texts[:at] + texts[at + 1:]
    else:
        helper, base = plain(words[at])
        if helper == 'do' and words[at - 1].text.lower() in SOLO:
            helper = 'does'
        front = [helper] + texts[:at] + [base] + texts[at + 1:]
    return write(front + ['?'])


def retell(name):
    def run(it):
        story = Story(it)
        if story.main is None:
            raise ValueError('There is nobody in it to follow.')
        if name not in story.targets():
            return it
        return story.retell(name).strip()
    return run


def unfold(it):
    """Open the short forms: don't is do not."""
    return write([word.text for word in LISTS.label(it)])


def element(number):
    found = [e for e in load_elements() if e.number == number]
    if not found:
        raise ValueError('E takes a number from 1 to 118, and it is {}.'.format(number))
    return [found[0].name]


def pieces(it):
    found = []
    for word in it:
        split = engine.take_apart(word.lower())[0]
        found += list(split.prefixes) + [split.root] + list(split.suffixes)
    return found


def grown(it):
    trees, found = engine.leaves(), []
    for word in it:
        root = engine.take_apart(word.lower())[0].root
        found += [leaf.text for leaf in trees.get(root, {}).values()]
    return found


def kinds(it):
    return [class_name(word) for word in LISTS.label(' '.join(it)) if word.type != 'mark']


def class_name(word):
    return 'verb' if word.type == 'particle' else word.type.rstrip('s')      # to, as in to go


def big(it):
    """The words that carry the meaning."""
    keep = ('nouns', 'verbs', 'adjectives', 'adverbs')
    return [word.text for word in LISTS.label(' '.join(it))
            if word.type in keep and word.group not in ('helping', 'being')]


def base(it):
    found = []
    for word in LISTS.label(' '.join(it)):
        low = word.text.lower()
        split = engine.take_apart(low)[0]
        known = [form for form, _ in sorter.bases(low) if form in LISTS.words]
        if word.type != 'mark':
            found.append(base_verb(word) or (known + [low])[0] if known or split.suffixes != ('s',)
                         else split.root)
    return found


def drop(it):
    first = {}
    for word in it:
        first.setdefault(word.lower(), word)
    return list(first.values())


def beats(word):
    """moved and makes have one beat, but wanted and boxes have two."""
    low = re.sub(r'(?<=[aeiouy])([^aeiouy]*[^aeiouytd])ed$', r'\1', word.lower())
    low = re.sub(r'(?<=[aeiouy])([^aeiouy]*[^aeiouysxzcghl])es$', r'\1', low)
    return engine.syllables(low)


def signs(it):
    return [{'+': 'plus', '-': 'minus', '?': 'open'}[found.mark] for found in polarity.read(it)]


def letters(it):
    low = ''.join(it).lower()
    lost = sorted({c for c in low if c.isalpha()} - set(faces.NUMBER))
    if lost:
        raise ValueError('L has no number for: {}'.format(' '.join(lost)))
    return sum(faces.NUMBER.get(c, 0) for c in low)


FUNCTIONS = {f.letter: f for f in (Function(*row) for row in (
    ('A', 'Adjectives', SENTENCE, WORDS, 'keep the adjectives', in_kind('adjectives')),
    ('B', 'Base', WORDS, WORDS, 'the dictionary form of each word', base),
    ('C', 'Count', WORDS, NUMBER, 'how many words', len),
    ('D', 'Drop', WORDS, WORDS, 'drop the repeats', drop),
    ('E', 'Element', NUMBER, WORDS, 'the element with this number', element),
    ('F', 'Flip', SENTENCE, SENTENCE, 'put one not in, or take it out', flip),
    ('G', 'Grow', WORDS, WORDS, 'real words that grow from each root', grown),
    ('H', 'Hash', ANYTHING, SEAL, 'its fingerprint, and the end of the wire', None),
    ('I', 'I', SENTENCE, SENTENCE, 'tell it as I', retell('I')),
    ('J', 'Junctions', SENTENCE, WORDS, 'keep the joining words',
     lambda it: [w.text for w in label(it) if w.text.lower() in JUNCTIONS]),
    ('K', 'Kinds', WORDS, WORDS, 'the class of each word', kinds),
    ('L', 'Letters', WORDS, NUMBER, 'add up the cube numbers of the letters', letters),
    ('M', 'Minus or plus', SENTENCE, WORDS, 'the sign of each clause', signs),
    ('N', 'Nouns', SENTENCE, WORDS, 'keep the nouns', in_kind('nouns')),
    ('O', 'Order', WORDS, WORDS, 'sort from A to Z', lambda it: sorted(it, key=str.lower)),
    ('P', 'Pieces', WORDS, WORDS, 'split into prefix, root and suffix', pieces),
    ('Q', 'Question', SENTENCE, SENTENCE, 'turn a statement into a question', ask),
    ('R', 'Root', WORDS, WORDS, 'the root of each word',
     lambda it: [engine.take_apart(word.lower())[0].root for word in it]),
    ('S', 'Syllables', WORDS, NUMBER, 'about how many beats',
     lambda it: sum(beats(word) for word in it)),
    ('T', 'They', SENTENCE, SENTENCE, 'tell it as they', retell('they')),
    ('U', 'Unfold', SENTENCE, SENTENCE, "open short forms: don't is do not", unfold),
    ('V', 'Verbs', SENTENCE, WORDS, 'keep the verbs', in_kind('verbs')),
    ('W', 'Words', SENTENCE, WORDS, 'every word', None),
    ('X', 'X out', WORDS, WORDS, 'cross out the small words', big),
    ('Y', 'You', SENTENCE, SENTENCE, 'tell it as you', retell('you')),
    ('Z', 'Zero up', NUMBER, WORDS, 'write the number in words',
     lambda it: (in_words(it) or 'zero').split())))}


def as_words(it):
    return [word.text for word in LISTS.label(it) if word.type != 'mark']


FUNCTIONS['W'] = FUNCTIONS['W']._replace(run=as_words)


# ---- the wires

def fits(gives, takes):
    """Whether what comes out of one function can go into the next."""
    return gives != SEAL and (takes in (gives, ANYTHING) or (gives, takes) == (SENTENCE, WORDS))


def read_wiring(text):
    """'F > Q' or 'fq' as a list of functions, after checking every wire."""
    found = re.findall(r'[A-Za-z]', text)
    if not found or re.search(r'[^A-Za-z\s>,.→-]', text):
        raise ValueError('Wire letters like this: F > Q')
    if len(found) > MOST:
        raise ValueError('That is {} letters, and the most I can wire is {}.'.format(
            len(found), MOST))
    wiring = [FUNCTIONS[letter.upper()] for letter in found]
    for one, two in zip([None] + wiring, wiring):
        gives, name = (one.gives, one.letter) if one else (SENTENCE, 'it')
        if not fits(gives, two.takes):
            end = 'is the end' if gives == SEAL else 'gives ' + article(gives)
            raise ValueError('The wire {} > {} does not fit: {} {}, and {} takes {}.'.format(
                name, two.letter, name, end, two.letter, article(two.takes)))
    return wiring


def article(kind):
    return kind if kind in (WORDS, ANYTHING) else 'a ' + kind


def text_of(it):
    return ', '.join(it) if isinstance(it, list) else str(it)


def run(wiring, it):
    """Yield each function with what comes out of it."""
    if len(it) > LONGEST:
        raise ValueError('It is too long. The most is {} letters.'.format(LONGEST))
    if not as_words(it):
        raise ValueError('Type a sentence for it, such as: The king moved.')
    kind = SENTENCE
    for function in wiring:
        if function.letter == 'H':
            it = short(leaf_mark(text_of(it).encode('utf-8')))
        else:
            it = function.run(as_words(it) if (kind, function.takes) == (SENTENCE, WORDS) else it)
        kind = function.gives
        yield function, it


def show(wiring, it):
    print('  {:<18}{}'.format('it', it))
    for function, result in run(wiring, it):
        print('  {:<18}{}'.format('{}  {}'.format(function.letter, function.name),
                                  text_of(result) or '(none)'))


def show_table():
    for f in FUNCTIONS.values():
        print('  {}  {:<15}{:<10}> {:<10}{}'.format(f.letter, f.name, f.takes, f.gives, f.does))


def groups():
    """{(takes, gives): letters}, in the order they are first used."""
    found = {}
    for f in FUNCTIONS.values():
        found.setdefault((f.takes, f.gives), []).append(f.letter)
    return found


def show_wires():
    total = sum(fits(a.gives, b.takes) for a in FUNCTIONS.values() for b in FUNCTIONS.values())
    for f in FUNCTIONS.values():
        after = [g.letter for g in FUNCTIONS.values() if fits(f.gives, g.takes)]
        print('  {}  gives {:<10}> {}'.format(f.letter, f.gives, ' '.join(after) or 'the end'))
    print('\n  {} of the {} possible wires fit.'.format(total, len(FUNCTIONS) ** 2))


def chart(wiring):
    drawing = Chart('LR')
    at, kind = drawing.node('it', 'fact', ('(["', '"])')), SENTENCE
    for number, f in enumerate(wiring, 1):
        last = number == len(wiring)
        node = drawing.node('{}: {}'.format(f.letter, f.name), 'result' if last else 'gate',
                            ('["', '"]'))
        drawing.link(at, node, kind)
        at, kind = node, f.gives
    return drawing.write()


def play():
    print('Type a sentence. It is "it" until you type another one. Then wire letters to it,\n'
          'such as F > Q. Type table for the letters, wires for what fits, or q to stop.')
    it = ''
    while True:
        try:
            text = input('\n{}: '.format('Letters, or a new sentence' if it else 'It')).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        try:
            if text.lower() in ('', 'q', 'quit') and not (it and text.isupper()):
                return
            if text.lower() in ('table', 'wires'):
                show_table() if text.lower() == 'table' else show_wires()
            elif it and ('>' in text or re.fullmatch('[A-Za-z]|[A-Z]+', text)):
                show(read_wiring(text), it)
            elif as_words(text):
                it = text
                print('  it is now: ' + it)
            else:
                print('  Type a sentence, such as: The king moved.')
        except ValueError as problem:
            print('  {}'.format(problem))


def main():
    parser = argparse.ArgumentParser(description='Wire 26 functions, A to Z, to a sentence.')
    parser.add_argument('wiring', nargs='?', help='letters joined by >, in quotes')
    parser.add_argument('it', nargs='*', help='the sentence, in quotes')
    parser.add_argument('--table', action='store_true', help='show the 26 functions')
    parser.add_argument('--wires', action='store_true', help='show which letters fit together')
    parser.add_argument('--chart', metavar='WIRING', help='write a wiring as a flowchart')
    args = parser.parse_args()
    try:
        if args.table:
            show_table()
        elif args.wires:
            show_wires()
        elif args.chart:
            print(chart(read_wiring(args.chart)))
        elif args.wiring:
            if not args.it:
                raise ValueError('Give the letters, then the sentence: "F > Q" "The king moved."')
            show(read_wiring(args.wiring), ' '.join(args.it))
        else:
            play()
    except ValueError as problem:
        parser.exit(1, '{}\n'.format(problem))


if __name__ == '__main__':
    main()
