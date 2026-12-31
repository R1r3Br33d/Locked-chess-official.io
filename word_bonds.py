"""Word Bonds: see which words in a sentence give, which take, and which share.

    python word_bonds.py "The cat chases a small mouse."      bond one sentence
    python word_bonds.py --talk "Where is the cat?" "In the garden."     bond two speakers
    python word_bonds.py --equations                          the five equations
    python word_bonds.py --classes                            the element of each word class
    python word_bonds.py --junctions                          what each joining word instructs
    python word_bonds.py                                      type sentences one at a time

IONIC     one word gives and the other takes. A verb gives a part to play: chases + cat.
COVALENT  two words share. "Small" and "mouse" are both about the same mouse.

A verb has hands, and each hand must hold one word: sleep has 1, chase has 2, give has up to 3.
A sentence is complete when its charge is 0: every hand is full and no word is left over.

A JUNCTION is a joining word, such as "and", "but" or "because". It has two sides and gives one
instruction. A side that is empty adds 1 to the charge.

The pulls are real Pauling electronegativities. Which class gets which element is a choice made
here, to match how the words behave, so this is a model of English and not a law of chemistry.
It works best on short, plain sentences. A word marked ? is a guess.
"""
import argparse
import math
import re
from collections import Counter, namedtuple

import sentence_sorter as sorter

Element = namedtuple('Element', 'symbol name pull why')
CLASSES = {
    'nouns': Element('F', 'fluorine', 3.98, 'pulls hardest: every verb needs one'),
    'pronouns': Element('Cl', 'chlorine', 3.16, "stands in for a noun, from fluorine's family"),
    'determiners': Element('N', 'nitrogen', 3.04, 'shares a noun: which one, how many'),
    'adjectives': Element('C', 'carbon', 2.55, 'shares a noun: what it is like'),
    'adverbs': Element('Si', 'silicon', 1.90, 'shares a verb or an adjective'),
    'prepositions': Element('Li', 'lithium', 0.98, 'gives one noun a place or a time'),
    'interjections': Element('Ne', 'neon', None, 'bonds with nothing: hello, wow')}
VERBS = {1: Element('Na', 'sodium', 0.93, 'a verb with 1 hand: sleep'),
         2: Element('Mg', 'magnesium', 1.31, 'a verb with 2 hands: chase'),
         3: Element('Sc', 'scandium', 1.36, 'a verb with 3 hands: give')}

# How many words a verb holds, fewest and most, counting who does it. "Eat" can hold 1 or 2.
HANDS = {verb: hands for hands, verbs in (
    ((1, 1), '''arrive come cry dance die fall function go hope laugh listen live look sit sleep
     smile talk think wait work'''),
    ((1, 2), '''answer attack bond break choose climb close cook decide draw drink drive eat
     escape feel finish fly follow forget grow guess hear help jump know learn leave lose meet
     move open paint plan play push remember return run see shout sing smell smelt speak stand
     start stop swim taste turn understand visit walk wash watch whisper win wish'''),
    ((1, 3), 'ask call pay read save teach write'),
    ((2, 2), '''be become build capture carry catch chase collect cut do enjoy evade explain fix
     guard hate have hit hold hug imagine kick like lift love need notice protect put sacrifice
     say seem share shield touch use want'''),
    ((2, 3), 'bring buy find give lend make offer sell send show take tell throw'))
    for verb in verbs.split()}
PAST = {past: verb for verb, *pasts in (line.split() for line in '''become became|grow grew grown|
lend lent|meet met|sell sold|show shown|sing sang sung|sleep slept|
teach taught|throw threw thrown'''.replace('\n', '').split('|')) for past in pasts}
LINKING = {'be', 'become', 'feel', 'look', 'seem', 'smell', 'taste'}     # can hold an adjective

Rule = namedtuple('Rule', 'name words instruct needs')
LIKE, VERB = 'like with like', 'a verb on both sides'
RULES = tuple(Rule(name, words.split(), instruct, needs) for name, words, instruct, needs in (
    ('JOIN', 'and', 'take both sides', LIKE),
    ('JOIN', 'nor', 'take neither side', LIKE),
    ('CHOOSE', 'or', 'pick a side', LIKE),
    ('TURN', 'but yet', 'take both sides, though this side goes against the other', LIKE),
    ('TURN', 'although though whereas',
     'take both sides, though this side goes against the other', VERB),
    ('REASON', 'because since as', 'this side is the cause of the other', VERB),
    ('RESULT', 'so', 'this side is the result of the other', VERB),
    ('CONDITION', 'if provided', 'when this side is true, so is the other', VERB),
    ('CONDITION', 'unless', 'when this side is not true, the other is', VERB),
    ('TIME', 'when while', 'both sides happen together', VERB),
    ('TIME', 'after once', 'this side happens first', VERB),
    ('TIME', 'before', 'this side happens second', VERB),
    ('TIME', 'until', 'the other side stops when this side starts', VERB),
    ('HOLD', 'that whether', 'this whole side fills a hand of the verb before it', VERB)))
JUNCTIONS = {word: rule for rule in RULES for word in rule.words}
Junction = namedtuple('Junction', 'word rule before after empty note')

Bond = namedtuple('Bond', 'left right gap')
Clause = namedtuple('Clause', 'verb hands held charge')
EQUATIONS = (
    ('gap = |pull of one word - pull of the other|', 'how unevenly they pull'),
    ('give = 1 - e^(-gap^2 / 4)', "how ionic the bond is (Pauling's equation)"),
    ('share = 1 - give', 'how covalent the bond is'),
    ('charge = hands - words held', '0 means the sentence is complete'),
    ('talk = shared words / all words', 'how covalent a talk between two people is'))


def give(gap):
    """How ionic a bond is, from 0 to 1."""
    return 1 - math.exp(-gap * gap / 4)


def kind(gap):
    """The usual school limits: 0.4 and 1.7."""
    return 'ionic' if gap > 1.7 else 'polar covalent' if gap >= 0.4 else 'covalent'


def forms(word):
    low = word.lower()
    past = [PAST[low]] if low in PAST else []
    return [low] + [base for base, _ in sorter.bases(low)] + past


def base_verb(word):
    """The dictionary form, if it is a verb whose hands are listed."""
    if word.group == 'being':
        return 'be'
    if word.text.lower() in ('has', 'had'):
        return 'have'
    if word.text.lower() in ('does', 'did', 'done'):
        return 'do'
    return next((form for form in forms(word.text) if form in HANDS), None)


class Atom:
    """One word in a sentence, with the element of its class."""

    def __init__(self, word, element):
        self.text = word.text + ('?' if word.guessed else '')
        self.element = element


class Molecule:
    """Bonds a labelled sentence, one clause at a time."""

    def __init__(self, words):
        self.words = self.mend(words)
        self.bonds, self.clauses, self.formula, self.loose = [], [], [], []
        self.asks = bool(words) and words[-1].text == '?'
        self.subject = None         # who did it in the last clause, for "eats and sleeps"
        self.start()
        self.read()

    @staticmethod
    def mend(words):
        """The sorter guesses words that aren't in its lists. The verbs in HANDS, and the words
        that came before, put some of those guesses right."""
        words = list(words)
        main = helper = False       # has this clause had its verb yet, or only a helper?
        for i, word in enumerate(words):
            last = words[i - 1] if i else sorter.Word('', 'mark', '', False)
            after = words[i + 1] if i + 1 < len(words) else sorter.Word('', 'mark', '', False)
            listed = any(form in HANDS for form in forms(word.text))
            unsure = word.guessed and word.type == 'nouns'
            if word.type in ('mark', 'conjunctions'):
                joins = word.type == 'conjunctions' and word.group == 'joining'
                main, helper = main and joins, False
            elif word.type == 'verbs' and last.type == 'mark' and after.group == 'being':
                words[i] = word._replace(type='nouns', group='ideas')           # love is
            elif unsure and word.text.lower().endswith(('able', 'ible', 'ful', 'ous')):
                words[i] = word._replace(type='adjectives', group='quality')    # if possible
            elif unsure and last.group == 'being' and word.text.lower().endswith('ed'):
                words[i] = word._replace(type='verbs', group='action')          # was chased
                main = True
            elif unsure and listed and (helper and not main or last.guessed
                                        and last.type == 'adjectives'):
                words[i] = word._replace(type='verbs', group='action')          # does the cat sleep
                if last.type == 'adjectives':
                    words[i - 1] = last._replace(type='nouns', group='things')
                main = True
            elif (unsure and listed and main and last.type == 'conjunctions'
                  and after.type != 'nouns'):
                words[i] = word._replace(type='verbs', group='action')          # eats and sleeps
            elif word.type == 'verbs' and word.guessed and after.type == 'verbs' and not listed:
                words[i] = word._replace(type='nouns', group='things')          # grey mouse eats
                if last.guessed and last.type == 'nouns':
                    words[i - 1] = last._replace(type='adjectives', group='quality')
            elif word.type == 'verbs' and word.group == 'helping':
                helper = True
            elif word.type == 'verbs':
                if (main and word.guessed and not listed
                        and last.guessed and last.type == 'nouns'):
                    words[i - 1] = last._replace(type='adjectives', group='quality')
                    words[i] = word._replace(type='nouns', group='things')      # the lazy dog
                main = True
        return words

    def start(self):
        self.verb, self.held, self.waiting, self.phrases = None, [], [], []
        self.passive = self.shared = False

    def atom(self, word):
        return Atom(word, CLASSES.get(word.type))

    def join(self, left, right):
        self.bonds.append(Bond(left, right, round(abs(left.element.pull - right.element.pull), 2)))

    def next_type(self, i):
        return self.words[i].type if i < len(self.words) else 'mark'

    def verb_after(self, i):
        """The place of the next verb in this clause, or None."""
        while self.next_type(i) not in ('mark', 'conjunctions', 'particle', 'prepositions'):
            if self.words[i].type == 'verbs':
                return i
            i += 1
        return None

    # ---- parts of a clause

    def phrase(self, i):
        """Read a noun or adjective phrase. Return (its main atom, its word, the next place)."""
        sharing, degree, last = [], [], None
        while self.next_type(i) in ('determiners', 'adjectives', 'adverbs', 'nouns', 'pronouns'):
            word = self.words[i]
            if word.type == 'adverbs':
                if word.group != 'degree' or self.next_type(i + 1) not in (
                        'adjectives', 'adverbs', 'determiners'):
                    break
                degree.append(self.atom(word))
                i += 1
                continue
            if last and last[1].type == 'pronouns' or word.type == 'pronouns' and last:
                break
            if last and last[1].type == 'nouns' and word.type != 'nouns':
                break
            if last:
                sharing.append(last[0])
            last = (self.atom(word), word)
            for adverb in degree:
                self.join(adverb, last[0])
            degree = []
            i += 1
            if (self.next_type(i) == 'conjunctions' and self.words[i].group == 'joining'
                    and word.type == 'adjectives' and self.next_type(i + 1) == 'adjectives'):
                other = self.atom(self.words[i + 1])        # small and grey
                self.join(last[0], other)
                sharing.append(last[0])
                last = (other, self.words[i + 1])
                i += 2
        if not last:
            return None, None, i
        for atom in sharing:
            self.join(atom, last[0])
        return last[0], last[1], i

    def pair(self, i, atom, commas=True):
        """Join "cat and dog" into one: they share the same part. A list can use commas."""
        while i < len(self.words):
            comma = commas and self.words[i].text == ','
            if comma and self.next_type(i + 1) == 'conjunctions':
                i += 1                                      # cats, dogs, and birds
            joins = comma or (self.words[i].type == 'conjunctions'
                              and self.words[i].group == 'joining')
            if not joins or self.next_type(i + 1) not in (
                    'determiners', 'adjectives', 'nouns', 'pronouns'):
                break
            if self.verb and self.verb_after(i + 1) is not None:
                break                                       # a new clause: and the dog sleeps
            other, _, i = self.phrase(i + 1)
            self.join(atom, other)
        return i

    def hold(self, atom, word):
        """Give a word to a hand of the verb, unless it only tells the time."""
        if self.verb and word.group == 'times' and base_verb(self.verb) != 'be':
            self.phrases.append([atom.element.symbol])
        elif self.verb:
            self.held.append(atom)
        else:
            self.waiting.append(atom)

    def wants_more(self):
        return self.verb and base_verb(self.verb) == 'be' and len(self.held) < 2

    # ---- the whole sentence

    def read(self):
        i, adverbs = 0, []
        while i < len(self.words):
            word = self.words[i]
            if word.type == 'mark':
                if word.text != ',' or self.verb and self.verb_after(i + 1) is not None:
                    self.finish(adverbs)            # if you leave, I will cry
                    adverbs = []
                    self.shared = word.text == ',' and self.next_type(i + 1) == 'verbs'
                i += 1
            elif word.type == 'interjections':
                self.loose.append(self.atom(word))
                i += 1
            elif word.type == 'conjunctions':
                joins = word.group in ('joining', 'contrast') and word.text.lower() != 'that'
                if self.verb and word.text.lower() in ('that', 'whether'):
                    self.held.append(None)                  # said that he left
                self.finish(adverbs)
                adverbs = []
                self.shared = joins and self.next_type(i + 1) in ('verbs', 'adverbs')
                i += 1
            elif word.type == 'particle':                   # want to eat: "to eat" fills a hand
                after = self.verb_after(i + 1)
                if self.verb and after is not None:
                    self.held.append(None)
                    self.finish(adverbs)
                    adverbs, self.shared = [], True
                i += 1
            elif word.type == 'prepositions':
                atom, _, after = self.phrase(i + 1)
                giver = self.atom(word)
                if atom:
                    self.join(giver, atom)
                    after = self.pair(after, atom, commas=False)
                    symbols = [giver.element.symbol, atom.element.symbol]
                    if self.wants_more():
                        self.held.append(giver)             # is + in the garden
                    self.phrases.append(symbols)
                else:
                    self.loose.append(giver)
                i = max(after, i + 1)
            elif word.type == 'verbs':
                i = self.take_verb(i)
            else:
                atom, main, after = self.phrase(i)
                if atom:
                    i = self.pair(after, atom)
                    if self.verb and self.next_type(i) == 'verbs':
                        self.held.append(None)              # said he left, help him run
                        self.finish(adverbs)
                        adverbs, self.waiting = [], [atom]
                    elif (self.verb and self.verb.group == 'movement' and main.group == 'places'
                            and after == i and self.words[after - 2] is self.verb):
                        adverbs.append(Atom(main, CLASSES['adverbs']))         # go home
                    else:
                        self.hold(atom, main)
                else:
                    atom = self.atom(word)
                    if self.wants_more() and word.group in ('place', 'question', 'time') or (
                            word.group in ('question', 'place') and self.next_type(i + 1) == 'verbs'
                            and self.words[i + 1].group == 'being'):
                        self.hold(atom, word._replace(group=''))               # where is, is here
                    else:
                        adverbs.append(atom)
                    i += 1
        self.finish(adverbs)

    def take_verb(self, i):
        """Read a verb. Helpers melt into the verb they help: did not give = give."""
        word, after = self.words[i], self.verb_after(i + 1)
        if after is not None and word.group in ('helping', 'being'):
            helped = self.words[after]
            ing = helped.text.lower().endswith('ing')
            between = [w for w in self.words[i + 1:after] if w.type not in ('adverbs', 'verbs')]
            if word.group == 'helping' or ing or not between:
                self.passive = word.group == 'being' and not ing and helped.group != 'being'
                return i + 1
        if self.verb:                                       # a second verb: help him run
            self.held.append(None)
            self.finish([])
            self.shared = True
        first = not self.waiting and not self.shared and not self.passive
        self.verb, self.held, self.waiting = word, self.waiting, []
        if self.shared:
            self.held.append(self.subject or Atom(sorter.Word('someone', '', '', False),
                                                  CLASSES['pronouns']))
        elif first and not self.asks and base_verb(word) != 'be':
            self.held.append(Atom(sorter.Word('(you)', '', '', False), CLASSES['pronouns']))
        return i + 1

    def finish(self, adverbs):
        """End a clause: count the hands, work out the charge and join the verb's words."""
        phrases = [''.join(symbols) for symbols in self.phrases]
        if not self.verb:
            left = adverbs if self.waiting or phrases else []
            self.loose += [atom for atom in adverbs if atom not in left]
            if self.waiting or phrases:
                self.formula.append('·'.join([a.element.symbol for a in self.waiting] + phrases))
            self.start()
            return
        name = base_verb(self.verb)
        least, most = HANDS.get(name, (1, 2))
        if self.passive:                                    # was chased: one hand is put away
            least, most = max(1, least - 1), max(1, most - 1)
        held = self.held
        adjectives = [a for a in held if a and a.element.symbol == 'C']
        if adjectives and name in LINKING:
            most = max(most, 2)
        hands = min(max(len(held), least), most)
        verb = Atom(self.verb._replace(guessed=name is None), VERBS[hands])
        for atom in held:
            if atom:
                self.join(verb, atom)
        for atom in adverbs:
            self.join(atom, verb)
        self.clauses.append(Clause(verb, hands, held, hands - len(held)))
        counts = Counter(a.element.symbol for a in held if a and a.element.symbol != 'Li')
        salt = verb.element.symbol + ''.join(
            symbol + (str(counts[symbol]) if counts[symbol] > 1 else '')
            for symbol in ('C', 'Si', 'N', 'Cl', 'F') if counts[symbol])
        self.formula.append('·'.join([salt] + phrases))
        self.subject = held[0] if held and held[0] else self.subject
        self.start()


def has_verb(words):
    """An adjective alone will do: if possible, when ready."""
    return any(word.type in ('verbs', 'adjectives') for word in words)


def side_kind(words, first):
    """What the side of a junction is made of, read from the end that touches the junction."""
    kinds = {'nouns': 'thing', 'pronouns': 'thing', 'adjectives': 'quality', 'verbs': 'action',
             'adverbs': 'manner', 'determiners': 'count', 'prepositions': 'place'}
    found = [kinds[word.type] for word in words if word.type in kinds]
    if not first:
        return found[-1] if found else None
    while len(found) > 1 and found[0] in ('count', 'manner') or found[:2] == ['quality', 'thing']:
        found = found[1:]
    return found[0] if found else None


def split_front(words):
    """If you leave, I will cry: the first side ends at the comma, or before the next doer."""
    comma = next((i for i, word in enumerate(words) if word.text == ','), None)
    if comma is not None:
        return words[:comma], words[comma + 1:]
    verbs = [i for i, word in enumerate(words) if word.type == 'verbs' and word.group != 'helping']
    if len(verbs) < 2:
        return words, []
    cut = verbs[1]
    doer = ('determiners', 'adjectives', 'nouns', 'pronouns')
    while cut - 1 > verbs[0] and (words[cut - 1].type in doer or words[cut - 1].group == 'helping'):
        cut -= 1
    return words[:cut], words[cut:]


def junctions(words):
    """Find every junction, with the words on each side and how many sides are empty."""
    found = []
    ends = [i for i, word in enumerate(words) if word.type == 'mark' and word.text != ',']
    for i, word in enumerate(words):
        rule = JUNCTIONS.get(word.text.lower())
        if word.type != 'conjunctions' or not rule:
            continue
        start = max([end + 1 for end in ends if end < i], default=0)
        stop = min([end for end in ends if end > i], default=len(words))
        others = [j for j in range(start, stop) if words[j].type == 'conjunctions' and j != i]
        before = words[max([start] + [j + 1 for j in others if j < i]):i]
        after = words[i + 1:min([stop] + [j for j in others if j > i])]
        if i == start and rule.needs == VERB:
            after, before = split_front(words[i + 1:stop])
        before, after = ([w for w in side if w.type != 'mark'] for side in (before, after))
        note = None
        if before and after:
            if rule.needs == VERB:
                if not has_verb(before) or not has_verb(after):
                    note = 'needs a verb on both sides'
            elif side_kind(before, False) != side_kind(after, True) and not (
                    has_verb(before) and any(w.type in ('verbs', 'prepositions') for w in after)):
                note = 'joins two different kinds: {} and {}'.format(
                    side_kind(before, False), side_kind(after, True))
        found.append(Junction(word, rule, before, after, (not before) + (not after), note))
    return found


def bond(sentence, lists=sorter.Sorter()):
    return Molecule(lists.label(sentence))


def verdict(clause):
    """Say what a charge means in plain words."""
    count = abs(clause.charge)
    words = '{} word{}'.format(count, '' if count == 1 else 's')
    if clause.charge > 0:
        return 'not complete: "{}" still needs {}'.format(clause.verb.text, words)
    if clause.charge < 0:
        return '{} too many: "{}" has no hand left'.format(words, clause.verb.text)
    return 'complete'


def total(molecule):
    """(words missing, words too many), counting the empty side of a junction as missing."""
    missing = sum(joint.empty for joint in junctions(molecule.words))
    missing += sum(max(clause.charge, 0) for clause in molecule.clauses)
    return missing, -sum(min(clause.charge, 0) for clause in molecule.clauses)


def total_text(molecule):
    missing, extra = total(molecule)
    return ', '.join(filter(None, (
        missing and '{} missing'.format(missing), extra and '{} too many'.format(extra)))
    ) or '0, complete'


def show(sentence):
    molecule = bond(sentence)
    print('\n  ' + sentence.strip())
    if molecule.bonds:
        print('\n  {:<26}{:<16}{:>4}{:>8}{:>8}'.format('BONDS', 'kind', 'gap', 'give', 'share'))
    order = ('ionic', 'polar covalent', 'covalent')
    for tie in sorted(molecule.bonds, key=lambda tie: order.index(kind(tie.gap))):
        part = give(tie.gap)
        print('  {:<26}{:<16}{:.2f}{:>6.0f} %{:>6.0f} %'.format(
            '{} + {}'.format(tie.left.text, tie.right.text), kind(tie.gap), tie.gap,
            100 * part, 100 - round(100 * part)))
    if molecule.loose:
        print('\n  ALONE     ' + ', '.join(atom.text for atom in molecule.loose))
    print()
    for clause in molecule.clauses:
        held = ''.join(', {} -1'.format(atom.text if atom else 'the next verb')
                       for atom in clause.held)
        print('  CHARGE    {} +{}{}  =  {:+d}'.format(
            clause.verb.text, clause.hands, held, clause.charge).replace('+0', '0'))
        print('            ' + verdict(clause))
    if not molecule.clauses:
        print('  CHARGE    there is no verb, so this is a phrase and not a sentence')
    joints = junctions(molecule.words)
    for joint in joints:
        before, after = (' '.join(word.text for word in side) or '(empty)'
                         for side in (joint.before, joint.after))
        print('  JUNCTION  {}  =  {}: {}'.format(
            joint.word.text, joint.rule.name, joint.rule.instruct))
        print('            this side: {}  |  the other: {}{}'.format(
            after, before, '  =  +{}'.format(joint.empty) if joint.empty else ''))
        if joint.note:
            print('            check it: ' + joint.note)
    if joints or len(molecule.clauses) > 1:
        print('  TOTAL     ' + total_text(molecule))
    if molecule.formula:
        print('  FORMULA   ' + '  +  '.join(molecule.formula))
    if molecule.bonds:
        whole = sum(give(tie.gap) for tie in molecule.bonds) / len(molecule.bonds)
        print('  WHOLE     {:.0f} % give (ionic), {} % share (covalent)'.format(
            100 * whole, 100 - round(100 * whole)))


# ---- two people talking

ASKS = {'who': 'Who', 'whom': 'Who', 'whose': 'Who', 'what': 'What', 'which': 'What',
        'when': 'When', 'where': 'Where', 'why': 'Why', 'how': 'How'}


def question(words):
    """What a line asks for: one of the six questions, Yes or no, or None."""
    if not words:
        return None
    first = next((w for w in words if w.type not in ('interjections', 'mark')), words[0])
    if first.text.lower() in ASKS and (words[-1].text == '?' or first is words[0]):
        return ASKS[first.text.lower()]
    return 'Yes or no' if words[-1].text == '?' else None


def fills(asked, words):
    """True if a reply has the kind of word the question left open."""
    if asked == 'Yes or no':
        return any(w.text.lower() in ('yes', 'no', 'not', 'maybe', 'sure', 'okay') for w in words)
    if asked == 'How':
        return any(w.type == 'adjectives' or w.type == 'adverbs' and w.group == 'manner'
                   or w.text.lower() in ('by', 'with', 'like') for w in words)
    found = sorter.answers(words)
    if asked == 'What':
        return bool(found['What'] or found['Who'])
    return bool(found[asked])


def meanings(words):
    """The words that carry meaning, each once: nouns, main verbs, adjectives and adverbs."""
    kept = []
    for word in words:
        if (word.type in ('nouns', 'verbs', 'adjectives', 'adverbs')
                and word.group not in ('being', 'helping', 'question', 'degree')
                and not any(set(forms(word.text)) & set(forms(old)) for old in kept)):
            kept.append(word.text.lower())
    return kept


def talk(first, second):
    lists = sorter.Sorter()
    lines = lists.label(first), lists.label(second)
    said = [meanings(words) for words in lines]
    shared = [w for w in said[0] if any(set(forms(w)) & set(forms(x)) for x in said[1])]
    new = [[w for w in mine if not any(set(forms(w)) & set(forms(x)) for x in theirs)]
           for mine, theirs in (said, said[::-1])]
    total = len(shared) + len(new[0]) + len(new[1])
    print('\n  A   {}\n  B   {}\n'.format(first.strip(), second.strip()))
    print('  A gives   {}\n  B gives   {}\n  BOTH      {}'.format(
        *(', '.join(words) or '-' for words in (new[0], new[1], shared))))
    if total:
        part = len(shared) / total
        print('\n  SHARE     {} of {} words = {:.0f} %, so this talk is {}'.format(
            len(shared), total, 100 * part, 'covalent: they share' if part >= 0.5 else
            'ionic: they mostly give each other new words'))
    asked = question(lines[0])
    if asked:
        done = fills(asked, lines[1])
        print('  CHARGE    A asks {} +1, B {}'.format(asked, 'answers -1  =  0, complete' if done
              else 'leaves it open  =  +1, still waiting for an answer'))
    else:
        empty = sum(max(clause.charge, 0) for clause in Molecule(lines[0]).clauses)
        print('  CHARGE    ' + ("A's line still needs {} word{}  =  +{}".format(
            empty, '' if empty == 1 else 's', empty) if empty
            else 'A leaves nothing open  =  0, complete'))


def show_equations():
    print()
    for number, (equation, means) in enumerate(EQUATIONS, 1):
        print('  {}. {:<47}{}'.format(number, equation, means))
    print('\n  Under a gap of 0.4 a bond is covalent, up to 1.7 it is polar covalent (shared, but')
    print('  not evenly), and over 1.7 it is ionic.')


def show_junctions():
    print('\n  A junction has two sides. "This side" is the one after the joining word.\n')
    print('  {:<11}{:<27}{}'.format('JUNCTION', 'words', 'instruction'))
    for rule in RULES:
        print('  {:<11}{:<27}{}'.format(rule.name, ', '.join(rule.words), rule.instruct))
    print("""
  THE RULESET
  1. Find the joining word and read its two sides.
  2. An empty side adds 1 to the charge.
  3. And, nor, or, but and yet join like with like: a thing with a thing, a verb with a verb.
  4. The others need a verb on both sides.
  5. Do what the junction instructs.
  6. A full stop closes every junction. The total charge should then be 0.""")


def show_classes():
    print('\n  {:<16}{:<15}{:>5}   {}'.format('CLASS', 'element', 'pull', 'why'))
    rows = [('verb, {} hand{}'.format(n, 's' if n > 1 else ''), e) for n, e in VERBS.items()]
    for name, element in [(name[:-1], e) for name, e in CLASSES.items()] + rows:
        pull = '-' if element.pull is None else '{:.2f}'.format(element.pull)
        print('  {:<16}{:<15}{:>5}   {}'.format(
            name, '{} {}'.format(element.symbol, element.name), pull, element.why))
    print('\n  A conjunction has no element: it is a junction. See --junctions.')


def main():
    parser = argparse.ArgumentParser(description='See how the words of a sentence bond.')
    parser.add_argument('sentence', nargs='*', help='a sentence, in quotes')
    parser.add_argument('--talk', nargs=2, metavar=('A', 'B'), help='two people, one line each')
    parser.add_argument('--equations', action='store_true', help='show the five equations')
    parser.add_argument('--classes', action='store_true', help='show the element of each class')
    parser.add_argument('--junctions', action='store_true', help='show the junction ruleset')
    args = parser.parse_args()
    if args.talk:
        talk(*args.talk)
    elif args.equations:
        show_equations()
    elif args.classes:
        show_classes()
    elif args.junctions:
        show_junctions()
    elif args.sentence:
        text = ' '.join(args.sentence)
        if not re.search(r'\w', text):
            parser.error('type a sentence with at least one word')
        show(text)
    else:
        print('Type a sentence, or q to quit.')
        try:
            while True:
                text = input('> ').strip()
                if text.lower() in ('', 'q'):
                    return
                if re.search(r'\w', text):
                    show(text)
                else:
                    print('  Type at least one word.')
        except (EOFError, KeyboardInterrupt):
            print()


if __name__ == '__main__':
    main()
