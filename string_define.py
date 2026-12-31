"""String define: say what any string is, and keep your own definitions.

    python string_define.py "The cat chases a small mouse."    define a string
    python string_define.py "cat = a small animal that purrs"  give a string your own meaning
    python string_define.py --list                             see the meanings you have given
    python string_define.py --forget cat                       take one away
    python string_define.py --rules                            how each kind of string is defined

A STRING is characters in a row. The order counts: "tea" and "eat" are two strings.
Strings climb a ladder: character, word, phrase, clause, sentence, text.

A DEFINITION says two things: the kind of thing it is, and what sets it apart.

    cat   =   animal   +   small, that purrs
    term      kind         apart

It must not lead back to the word it defines, or it tells you nothing.
"""
import argparse
import json
import os
import re
from collections import deque
from pathlib import Path

import letter_faces as faces
import point_of_view
import polarity
import sentence_sorter as sorter
import word_bonds as bonds
import word_class
import word_engine as engine

SAVED = Path.home() / '.cube_quest_strings.json'
LADDER = (    # (kind of string, what it is, how to climb to the next)
    ('character', 'one letter, digit, mark or space', 'put letters in a row to make a word'),
    ('word', 'letters in a row that carry a meaning', 'put words together to make a phrase'),
    ('phrase', 'words in a row with no verb to hold them', 'add a verb to make a clause'),
    ('clause', 'a verb with words in its hands', 'end it with . or ? or !'),
    ('sentence', 'complete clauses with an end mark: charge 0', 'add a sentence to make a text'),
    ('text', 'sentences in a row', ''))
NEXT = {kind: climb for kind, _, climb in LADDER}
SHORT = {'mr.', 'mrs.', 'ms.', 'dr.', 'st.', 'vs.', 'e.g.', 'i.e.', 'etc.'}   # not a full stop
WRITTEN = re.compile(r"[^\W\d_]+(?:['\u2019-][^\W\d_]+)*|\d+(?:[.,:]\d+)*")
DEFINES = re.compile(r"\s*([^\W\d_][^=\d_]{0,59}?)\s*=\s*(\S.*?)\s*", re.S)
SORTS = {'kind', 'type', 'sort', 'form'}      # in "a kind of bird", the kind is bird
STARTERS = set('that which who whom whose where when to because if as than not'.split())
THINGS = set('building clothing drawing feeling meaning meeting painting'.split())
LISTS = sorter.load()


def counted(count, thing):
    return '{} {}{}'.format(count, thing, '' if count == 1 else 's')


# ---- your own definitions

class Meanings:
    """The definitions you have given, kept in one file."""

    def __init__(self, path=SAVED):
        self.path, self.words = Path(path), {}
        if self.path.exists():
            try:
                words = json.loads(self.path.read_text(encoding='utf-8'))
                if not all(isinstance(text, str) for text in words.values()):
                    raise ValueError
            except (ValueError, AttributeError):
                raise SystemExit("I can't read {}. Move it away to start again.".format(self.path))
            self.words = words

    def save(self):
        spare = self.path.with_name(self.path.name + '.new')
        spare.write_text(json.dumps(self.words, indent=2, sort_keys=True), encoding='utf-8')
        os.replace(str(spare), str(self.path))

    def term(self, text):
        """The defined term that this text is, or is a form of: cats is a form of cat."""
        low = tidy(text)
        forms = [low] + [base for base, _ in sorter.bases(low)] if low else []
        return next((form for form in forms if form in self.words), None)

    def circle(self, term):
        """The shortest way that a definition leads back to its own term, or nothing."""
        ways, seen = deque([[term]]), set()
        while ways:
            way = ways.popleft()
            meaning = tidy(self.words[way[-1]])
            phrases = [term for term in self.words if ' ' in term
                       and re.search(r'\b{}\b'.format(re.escape(term)), meaning)]
            for word in WRITTEN.findall(meaning) + phrases:
                found = self.term(word)
                if found == term:
                    return way + [term]
                if found and found not in seen:
                    seen.add(found)
                    ways.append(way + [found])
        return []

    def chain(self, term):
        """Follow the kinds upward: cat, animal, living thing."""
        found = [term]
        while found[-1] in self.words:
            kind = split_meaning(self.words[found[-1]])[0]
            kind = kind and (self.term(kind) or kind)
            if not kind or kind in found:
                break
            found.append(kind)
        return found


def tidy(text):
    return ' '.join(text.lower().replace('\u2019', "'").split()).strip('.,;:!?"')


def kinds_of(word):
    """The classes on my lists for a word as it stands, without guessing."""
    return {word_class.FOLDER[folder] for folder, _ in LISTS.get(word.lower(), [])}


def told_after(words, i):
    """Whether word i is a verb that tells more about the word before it: food made of flour."""
    low = words[i].lower()
    if i == 0 or low in THINGS or 'noun' in kinds_of(low) or 'adjective' in kinds_of(words[i - 1]):
        return False
    return (low in bonds.PAST or low in sorter.IRREGULAR
            or low.endswith(('ed', 'ing')) and any(
                base in bonds.HANDS or 'verb' in kinds_of(base) for base, _ in sorter.bases(low)))


def split_meaning(meaning):
    """Split a definition into the kind of thing it is and what sets it apart.

    The kind is the last word before the first word that starts a new part: a small animal that
    purrs, a tool for digging, a food made of flour.
    """
    words = sorter.split(meaning.strip().rstrip('.!?'))
    low = [word.lower() for word in words]
    if low[:1] == ['to'] and len(words) > 1:          # to run = to move fast
        return low[1], ' '.join(words[2:])
    start = 0
    while start < len(words) and 'determiner' in kinds_of(low[start]):
        start += 1
    if low[start + 1:start + 2] == ['of'] and low[start] in SORTS and len(words) > start + 2:
        start += 2                                    # a kind of small bird
        while start < len(words) - 1 and 'determiner' in kinds_of(low[start]):
            start += 1
    if start and (start == len(words) or low[start] in STARTERS):
        start -= 1                                    # one who bakes bread
    end = start + 1
    while end < len(words):
        kinds, after = kinds_of(low[end]), low[end + 1:end + 2]
        if low[end] in ('and', 'or', ','):
            if 'adjective' not in kinds_of(low[end - 1]):
                break                                 # but go on after: a black or white piece
        elif (low[end] in STARTERS or 'pronoun' in kinds or not words[end][0].isalnum()
              or 'preposition' in kinds and (not kinds & {'adjective', 'noun'}
                                             or after and 'determiner' in kinds_of(after[0]))
              or told_after(words, end)):
            break
        end += 1
    if start >= len(words) or not words[end - 1][0].isalpha():
        return None, ''
    kind = low[end - 1]
    if not start and kinds_of(kind) and kinds_of(kind) <= {'adjective', 'adverb'}:
        return None, ''                               # big = not small: a quality, not a thing
    parts = (' '.join(words[start:end - 1]), ' '.join(words[end:]))
    return kind, ', '.join(filter(None, parts)).replace(' ,', ',')


# ---- what a string is

def sentences(text):
    """Split at the end marks, but not after a short form such as Dr."""
    found = []
    for piece in re.split(r'(?<=[.!?])\s+', text.strip()):
        if found and found[-1].split()[-1].lower() in SHORT:
            found[-1] += ' ' + piece
        else:
            found.append(piece)
    return found


def rung(text):
    """The kind of string, and what Word Bonds read in it if it has more than one word."""
    if not text:
        return 'empty string', None
    if len(text) == 1:
        return 'character', None
    written, ended = WRITTEN.findall(text), text.rstrip()[-1:] in ('.', '?', '!')
    if not written:
        return 'space' if text.isspace() else 'marks', None
    if len(written) == 1 and not ended:
        return 'number' if written[0][0].isdigit() else 'word', None
    if len([piece for piece in sentences(text) if WRITTEN.search(piece)]) > 1:
        return 'text', None
    molecule = bonds.bond(text)
    if not molecule.clauses:
        if len(written) == 1:
            return 'number' if written[0][0].isdigit() else 'word', None
        return 'phrase', molecule
    complete = bonds.total(molecule) == (0, 0)
    return 'sentence' if complete and ended else 'clause', molecule


def character(letter):
    if letter.isspace():
        return 'a space'
    if letter.isdigit():
        return 'a digit'
    if letter.isalpha():
        if letter.lower() == 'y':
            return 'a letter: a consonant in "yes", a vowel in "my"'
        return 'a letter: a ' + ('vowel' if letter.lower() in 'aeiou' else 'consonant') + (
            ', and a word by itself' if letter in 'aAI' else '')
    return 'a mark'


def say(name, text):
    print('  {:<10}{}'.format(name, text).rstrip())


def show_meaning(term, meanings):
    """Print a definition you gave, split into its kind and what sets it apart."""
    meaning = meanings.words[term]
    say('MEANS', '{}   (your definition{})'.format(meaning, ' of ' + term))
    kind, apart = split_meaning(meaning)
    if kind:
        say('  KIND', kind)
        say('  APART', apart or 'nothing yet. What sets it apart from any other {}?'.format(kind))
        chain = meanings.chain(term)
        if len(chain) > 2:
            say('  CHAIN', ' > '.join(chain))
    elif re.search('[a-z]', meaning, re.I):
        say('  KIND', 'not found. Try starting with the kind of thing it is.')
    circle = meanings.circle(term)
    if circle:
        say('  CIRCLE', ' > '.join(circle) + ': it leads back to itself, so it explains nothing')


def show_word(word, meanings):
    """The class, parts and meaning of one word."""
    found = word_class.classify(word)
    if found.classes:
        say('CLASS', ' or '.join(found.classes) + (' ? a guess' if found.guessed else ''))
    split, guessed, means = engine.Split((), word.lower(), ()), True, ''
    if re.fullmatch('[a-z]{2,}', word.lower()):
        split, guessed = engine.take_apart(word.lower())
        means = engine.build(*split).means if split.prefixes or split.suffixes else ''
    if means:
        say('PARTS', word_class.parts_text(split) + (' ? a guess' if guessed else ''))
    term = meanings.term(word)
    if term:
        show_meaning(term, meanings)
    elif means:
        say('MEANS', means + '   (from its parts)')
    else:
        say('MEANS', 'not defined yet. Give it a meaning: "{} = ..."'.format(word.lower()))
    letters = [letter for letter in word.lower() if letter in faces.NUMBER]
    if letters:
        say('CUBE', '{}   total {}'.format(
            ' '.join('{}{}'.format(letter, faces.NUMBER[letter]) for letter in letters),
            sum(faces.NUMBER[letter] for letter in letters)))


def show_words(text, molecule):
    """The words, point of view, junctions and charge of a phrase, clause or sentence."""
    say('WORDS', ', '.join('{} {}'.format(word.text, word_class.FOLDER.get(word.type, word.type))
                           for word in molecule.words if word.type != 'mark'))
    joints = bonds.junctions(molecule.words)
    for joint in joints:
        say('JUNCTION', '{} = {}: {}'.format(
            joint.word.text, joint.rule.name, joint.rule.instruct))
    view = point_of_view.view(text)
    if view:
        say('POV', view)
    if molecule.clauses:
        say('SIGN', polarity.view(text))
        say('VERBS', ', '.join(clause.verb.text for clause in molecule.clauses))
        say('CHARGE', bonds.total_text(molecule))


def define(text, meanings):
    """Say what a string is."""
    kind, molecule = rung(text)
    written = WRITTEN.findall(text)
    size = [counted(len(text), 'character')]
    if len(written) > 1:
        size.append(counted(len(written), 'word'))
    if molecule and molecule.clauses:
        size.append(counted(len(molecule.clauses), 'clause'))
    pieces = sentences(text) if kind == 'text' else []
    if pieces:
        size.append(counted(len(pieces), 'piece'))
    print()
    say('STRING', '"{}"'.format(text))
    say('IS', character(text) if kind == 'character' else kind)
    say('LENGTH', ', '.join(size))
    if kind == 'word':
        show_word(written[0], meanings)
    elif meanings.term(text):
        show_meaning(meanings.term(text), meanings)
    if molecule:
        show_words(text, molecule)
    for number, piece in enumerate(pieces, 1):
        say('  {}'.format(number), '{:<10}{}'.format(rung(piece)[0], piece))
    climb = NEXT.get(kind) if kind != 'character' or text.isalpha() else ''
    if kind == 'clause' and bonds.total(molecule) != (0, 0):
        climb = 'mend the charge until it is 0'
    if climb:
        say('NEXT', climb)
    if kind == 'sentence' and text.strip()[0].islower():
        say('', 'and start it with a capital letter')


def answer(text, meanings):
    """Define a string, or save a meaning if it is written as: term = meaning."""
    given = DEFINES.fullmatch(text)
    if not given:
        define(text, meanings)
        return
    term = re.sub('^(?:a|an|the|to) (?=.)', '', tidy(given.group(1)))
    if not term:
        raise ValueError('Write the word first, such as: cat = a small animal that purrs')
    old = meanings.words.get(term)
    meanings.words[term] = given.group(2)
    meanings.save()
    print()
    say('DEFINED', term)
    show_meaning(term, meanings)
    if old and old != given.group(2):
        say('BEFORE', old)


def show_list(meanings):
    if not meanings.words:
        print('\n  No meanings yet. Give one: "cat = a small animal that purrs"')
    for term, meaning in sorted(meanings.words.items()):
        print('  {} = {}'.format(term, meaning))


def forget(text, meanings):
    term = tidy(text)
    if term not in meanings.words:
        raise ValueError('"{}" has no meaning to forget.'.format(term))
    print('  Forgotten: {} = {}'.format(term, meanings.words.pop(term)))
    meanings.save()


def show_rules():
    print('\n  STRING    characters in a row. The order counts.\n')
    for kind, what, climb in LADDER:
        print('  {:<12}{:<44}{}'.format(kind, what, climb and '> ' + climb).rstrip())
    print("""
  TO DEFINE A STRING
  1. Name the kind of thing it is: a cat is an animal.
  2. Say what sets it apart from the others of its kind: small, and it purrs.
  3. Use words that are plainer than the one you define.
  4. Never lead back to it. "A cat is a cat" explains nothing.

  term = kind + what sets it apart""")


def play(meanings):
    print('Type any string to define it, or give one a meaning: cat = a small animal that purrs')
    print('Also: list, rules, forget WORD, or q to stop.')
    print('Put quotes around a string to define one of those words, such as "q" or "list".')
    while True:
        text = input('\nString: ')
        low = text.strip().lower()
        if low in ('', 'q'):
            return
        try:
            if re.fullmatch('"[^"]*"', text.strip()):
                define(text.strip()[1:-1], meanings)
            elif low == 'list':
                show_list(meanings)
            elif low == 'rules':
                show_rules()
            elif low.startswith('forget '):
                forget(low[7:], meanings)
            else:
                answer(text, meanings)
        except ValueError as problem:
            print('  ' + str(problem))


def main():
    parser = argparse.ArgumentParser(description='Say what a string is, and define your own.')
    parser.add_argument('text', nargs='*', help='a string, or: "word = its meaning"')
    parser.add_argument('--list', action='store_true', help='list the meanings you have given')
    parser.add_argument('--forget', metavar='WORD', help='take a meaning away')
    parser.add_argument('--rules', action='store_true', help='how each kind of string is defined')
    parser.add_argument('--file', default=str(SAVED),
                        help='file that keeps your meanings (default %(default)s)')
    args = parser.parse_args()
    if args.rules:
        show_rules()
        return
    meanings = Meanings(args.file)
    try:
        if args.forget is not None:
            forget(args.forget, meanings)
        elif args.list:
            show_list(meanings)
        elif args.text:
            answer(' '.join(args.text), meanings)
        else:
            play(meanings)
    except ValueError as problem:
        raise SystemExit(str(problem))
    except OSError as problem:
        raise SystemExit("I couldn't save that: {}".format(problem))
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')


if __name__ == '__main__':
    main()
