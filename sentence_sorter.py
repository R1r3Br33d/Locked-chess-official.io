"""Sentence Sorter: label each word's type and show who, what, when, where, why and how.

Known words come from the lists in english/. A word with more than one type is
decided by the words around it. A word that is not in the lists is guessed from
its ending and its neighbours, and marked with a question mark.

    python sentence_sorter.py "She smelted the gold at home."
    python sentence_sorter.py            type sentences one at a time
"""
import re
import sys
from collections import namedtuple
from pathlib import Path

LISTS = Path(__file__).resolve().parent / 'english'
Word = namedtuple('Word', 'text type group guessed')
QUESTIONS = [('Who', 'gold'), ('What', 'nickel'), ('When', 'mercury'),
             ('Where', 'titanium'), ('Why', 'silver'), ('How', 'tungsten')]
IRREGULAR = {}
for line in '''break broke broken|build built|buy bought|catch caught|cut|draw drew drawn|
drink drank drunk|eat ate eaten|give gave given|hold held|make made|take took taken|
write wrote written|bring brought|find found|lose lost|pay paid|put|send sent|win won|
come came|drive drove driven|fall fell fallen|fly flew flown|go went gone|run ran|sit sat|
stand stood|swim swam swum|leave left|feel felt|hear heard|see saw seen|say said|
speak spoke spoken|tell told|choose chose chosen|forget forgot forgotten|know knew known|
think thought|understand understood'''.replace('\n', '').split('|'):
    base, *forms = line.split()
    for form in forms:
        IRREGULAR[form] = base
PLURALS = {'men': 'man', 'women': 'woman', 'children': 'child'}
CONTRACTIONS = {"can't": 'can not', "won't": 'will not', "shan't": 'shall not'}
ENDINGS = {"n't": 'not', "'re": 'are', "'m": 'am', "'ll": 'will', "'ve": 'have', "'d": 'would'}
IS_SHORT = {'it', 'he', 'she', 'that', 'there', 'here', 'what', 'who', 'where', 'how'}
PERSONAL = {'subject', 'object', 'reflexive'}


def load():
    """Read the word lists into {word: [(type, group), ...]}."""
    words = {}
    for path in sorted(LISTS.glob('*/*.txt')):
        for word in path.read_text(encoding='utf-8').split():
            words.setdefault(word.lower(), []).append((path.parent.name, path.stem))
    if not words:
        raise SystemExit('No word lists found in {}'.format(LISTS))
    return words


def split(sentence):
    """Split into words and punctuation, opening contractions: don't > do not."""
    parts = []
    for token in re.findall(r"\w+(?:['-]\w+)*|[^\w\s]", sentence.replace('\u2019', "'")):
        low = token.lower()
        if low in CONTRACTIONS:
            parts += CONTRACTIONS[low].split()
            continue
        if low.endswith("'s") and low[:-2] in IS_SHORT:
            parts += [token[:-2], 'is']
            continue
        for ending, full in ENDINGS.items():
            if low.endswith(ending) and len(low) > len(ending):
                parts += [token[:-len(ending)], full]
                break
        else:
            parts.append(token)
    return parts


def bases(word):
    """Possible dictionary forms of an inflected word, with the types they allow."""
    if word in IRREGULAR:
        yield IRREGULAR[word], ('verbs',)
    if word in PLURALS:
        yield PLURALS[word], ('nouns',)
    for ending, types in (('s', ('nouns', 'verbs')), ('ed', ('verbs',)), ('ing', ('verbs',)),
                          ('er', ('adjectives',)), ('est', ('adjectives',))):
        if word.endswith(ending) and len(word) > len(ending) + 1:
            stem = word[:-len(ending)]
            yield stem, types
            if ending == 's':
                if stem.endswith('ie'):
                    yield stem[:-2] + 'y', types
                elif stem.endswith('e'):
                    yield stem[:-1], types
                continue
            yield stem + 'e', types
            if stem.endswith('i'):
                yield stem[:-1] + 'y', types
            if len(stem) > 2 and stem[-1] == stem[-2]:
                yield stem[:-1], types


class Sorter:
    def __init__(self):
        self.words = load()

    def choices(self, text):
        """Every (type, group) the lists allow for a word."""
        low = text.lower()
        found = list(self.words.get(low, []))
        for base, types in bases(low):
            found += [c for c in self.words.get(base, []) if c[0] in types and c not in found]
        if low.endswith('ly') and not found:
            stem = low[:-2]
            for base in (stem, stem[:-1] + 'y' if stem.endswith('i') else stem):
                if any(kind == 'adjectives' for kind, _ in self.words.get(base, [])):
                    return [('adverbs', 'manner')]
        return found

    def label(self, sentence):
        """Return a Word for every word and punctuation mark in the sentence."""
        texts = split(sentence)
        options = [self.choices(t) if t[0].isalnum() else [('mark', '')] for t in texts]
        done = []
        for i, text in enumerate(texts):
            done.append(self._decide(i, text, texts, options, done, sentence))
        return done

    def _decide(self, i, text, texts, options, done, sentence):
        low = text.lower()
        here = options[i]
        types = {kind for kind, _ in here}
        before = done[-1] if done and done[-1].type != 'mark' else None
        prev = before.type if before else None
        after = {kind for kind, _ in options[i + 1]} if i + 1 < len(texts) else {'mark'}
        # A noun phrase can follow if the next word may begin one (or is unknown).
        phrase = not after or bool(after & {'nouns', 'adjectives', 'determiners', 'pronouns'})
        in_phrase = prev in ('determiners', 'adjectives')

        def word(kind, group=None, guessed=False):
            groups = [g for k, g in here if k == kind]
            return Word(text, kind, group or (groups[0] if groups else ''), guessed)

        def verb_ahead():
            for later in options[i + 1:]:
                kinds = {kind for kind, _ in later}
                if 'mark' in kinds:
                    return False
                if 'verbs' in kinds:
                    return True
            return False

        if types == {'mark'}:
            return Word(text, 'mark', '', False)
        if text.isdigit():
            return Word(text, 'determiners', 'numbers', False)
        if low.endswith("'s"):
            return Word(text, 'determiners', 'possessives', False)
        if not here:
            return self._guess(text, i, done, before, after, phrase, in_phrase)

        if low == 'to':
            next_word = texts[i + 1].lower() if i + 1 < len(texts) else ''
            plain = any(k == 'verbs' for k, _ in self.words.get(next_word, []))
            if plain or not after:
                return Word(text, 'particle', 'purpose', False)
            return word('prepositions')
        if low == 'that' and phrase and prev == 'verbs' and verb_ahead():
            if after & {'determiners', 'pronouns'}:
                return word('conjunctions')
        if low == 'so' and after & {'adjectives', 'adverbs'}:
            return Word(text, 'adverbs', 'degree', False)
        if low == 'no':
            return word('interjections' if after == {'mark'} else 'determiners')
        if low in ('when', 'where', 'how', 'why'):
            asks = sentence.rstrip().endswith('?') and before is None
            if asks or 'conjunctions' not in types:
                return word('adverbs')
            return word('conjunctions')
        if types >= {'determiners', 'pronouns'}:
            noun_next = not after or bool(after & {'nouns', 'adjectives'})
            if 'determiners' in after and low in ('this', 'that', 'these', 'those'):
                noun_next = any(g == 'numbers' for _, g in options[i + 1])
            return word('determiners' if noun_next else 'pronouns')
        if types >= {'prepositions', 'conjunctions'}:
            return word('conjunctions' if verb_ahead() and self._clause(i, options)
                        else 'prepositions')
        if types >= {'adverbs', 'conjunctions'}:
            return word('adverbs' if after == {'mark'} else 'conjunctions')
        if 'prepositions' in types:
            if 'verbs' in types and prev in ('pronouns', 'nouns', 'particle'):
                return word('verbs')
            if phrase:
                return word('prepositions')
            return word('adverbs', None if 'adverbs' in types else 'place')
        if types >= {'determiners', 'nouns'}:
            counts = after & {'nouns', 'adjectives'} or not after
            if prev == 'determiners' and 'verbs' in after and i + 2 < len(texts):
                # 'the second move was': the word after next is the real verb.
                counts = counts or any(kind == 'verbs' for kind, _ in options[i + 2])
            return word('determiners' if counts else 'nouns')
        if types >= {'adjectives', 'adverbs'}:
            describes = in_phrase or 'nouns' in after or (before and before.group == 'being')
            if prev == 'adverbs' and len(done) > 1 and done[-2].group == 'being':
                describes = True
            return word('adjectives' if describes else 'adverbs')
        if 'verbs' in types and types & {'nouns', 'adjectives'}:
            other = 'adjectives' if 'adjectives' in types else 'nouns'
            if in_phrase or prev == 'prepositions':
                return word(other)
            if other == 'adjectives' and before and before.group == 'being':
                return word('adjectives')
            if prev in ('pronouns', 'nouns', 'particle', 'verbs', 'adverbs', None):
                if prev == 'verbs' and before.group not in ('helping', 'being'):
                    return word('nouns' if 'nouns' in types else other)
                return word('verbs')
            return word(other)
        if types == {'verbs'} and in_phrase and here[0][1] not in ('being', 'helping'):
            if 'nouns' in after or 'adjectives' in after:
                return Word(text, 'adjectives', 'quality', False)
            return Word(text, 'nouns', 'things', False)
        if 'adjectives' in types and 'nouns' not in after and 'adjectives' not in after and after:
            one = i + 1 < len(texts) and texts[i + 1].lower() == 'one'    # 'the good one'
            if prev in ('determiners', 'prepositions') and not one:
                return Word(text, 'nouns', 'things', False)
        return Word(text, here[0][0], here[0][1], False)

    @staticmethod
    def _clause(i, options):
        """True if a subject comes before the next verb, as in 'before she left'."""
        subject = False
        for later in options[i + 1:]:
            kinds = {kind for kind, _ in later}
            if not kinds or kinds & {'nouns', 'pronouns'}:
                if subject and ('subject' in {g for _, g in later}):
                    return False    # 'after dinner we talked': a second subject
                subject = True
            elif 'verbs' in kinds:
                return subject
        return False

    @staticmethod
    def _guess(text, i, done, before, after, phrase, in_phrase):
        low = text.lower()
        prev = before.type if before else None

        def guess(kind, group):
            return Word(text, kind, group, True)

        if text[0].isupper() and i > 0:
            return guess('nouns', 'people')
        if low.endswith('ly'):
            return guess('adverbs', 'manner')
        if in_phrase:
            if 'nouns' in after or 'adjectives' in after:
                return guess('adjectives', 'quality')
            return guess('nouns', 'things')
        negated = low_not(before) and len(done) > 1 and done[-2].group == 'helping'
        if prev == 'particle' or negated or (before and before.group == 'helping'):
            return guess('verbs', 'action')
        if prev in ('nouns', 'pronouns') or (prev == 'adverbs' and low.endswith(('ed', 's'))):
            return guess('verbs', 'action')
        if text[0].isupper() and 'verbs' in after | {'verbs' if not after else ''}:
            return guess('nouns', 'people')
        return guess('nouns', 'things')


def low_not(word):
    return word is not None and word.text.lower() == 'not'


def phrase_end(words, i):
    """Index just past the noun phrase that starts at i, including any 'of ...'."""
    while i < len(words) and words[i].type in ('determiners', 'adjectives', 'adverbs'):
        if words[i].type == 'adverbs' and words[i].group != 'degree':
            break
        i += 1
    if i < len(words) and words[i].type == 'pronouns':
        i += 1
    else:
        while i < len(words) and words[i].type == 'nouns':
            i += 1
    if i < len(words) - 1 and words[i].text.lower() == 'of':
        return phrase_end(words, i + 1)
    return i


def clause_end(words, i):
    """Index just past the clause that starts at i."""
    i += 1
    while i < len(words) and words[i].type not in ('mark', 'conjunctions'):
        i += 1
    return i


def answers(words):
    """Group the words under the six questions."""
    found = {question: [] for question, _ in QUESTIONS}
    i = 0
    while i < len(words):
        word = words[i]
        end = i + 1
        question = None
        if word.type == 'conjunctions' and word.group in ('cause', 'time', 'condition'):
            question = 'Why' if word.group == 'cause' and word.text.lower() != 'so' else 'When'
            if word.text.lower() == 'so':
                question = None
            else:
                end = clause_end(words, i)
        elif word.type == 'particle':
            question = 'Why'
            end = i + 2
            if end < len(words) and words[end].type != 'prepositions':
                end = max(end, phrase_end(words, end))
        elif word.type == 'prepositions':
            end = max(phrase_end(words, i + 1), i + 1)
            groups = {w.group for w in words[i + 1:end] if w.type == 'nouns'}
            if 'times' in groups or word.group == 'time' and word.text.lower() in (
                    'after', 'before', 'during', 'since', 'until'):
                question = 'When'
            elif 'quests' in groups and word.text.lower() == 'for':
                question = 'Why'
            elif word.text.lower() in ('with', 'without', 'by', 'like'):
                question = 'How'
            elif word.group == 'relation':
                question = 'What'
            else:
                question = 'Where'
        elif word.type == 'adverbs':
            question = {'time': 'When', 'frequency': 'When', 'place': 'Where',
                        'manner': 'How', 'degree': 'How'}.get(word.group)
        elif word.type == 'verbs':
            question = 'How'
        elif word.type in ('determiners', 'adjectives', 'nouns', 'pronouns'):
            end = max(phrase_end(words, i), i + 1)
            head = [w for w in words[i:end] if w.type in ('nouns', 'pronouns')]
            first = head[0] if head else word
            moving = i and words[i - 1].group == 'movement'
            if first.group == 'times':
                question = 'When'
            elif first.group == 'places' and moving:
                question = 'Where'
            elif first.group == 'question':
                question = None
            elif first.group == 'people' or (first.group in PERSONAL
                                             and first.text.lower() not in ('it', 'itself')):
                question = 'Who'
            else:
                question = 'What'
        if question:
            found[question].append(' '.join(w.text for w in words[i:end]))
        i = end
    return found


def report(sorter, sentence):
    words = sorter.label(sentence)
    print()
    for word in words:
        if word.type != 'mark':
            print('  {:<14}{}/{}{}'.format(word.text, word.type, word.group,
                                           '  ?' if word.guessed else ''))
    print()
    found = answers(words)
    for question, metal in QUESTIONS:
        print('  {:<6}({:<8}) {}'.format(question, metal, ' | '.join(found[question]) or '-'))
    if any(word.guessed for word in words):
        print('\n  ? = not in the word lists, so this is a guess')


def main():
    sorter = Sorter()
    if len(sys.argv) > 1:
        report(sorter, ' '.join(sys.argv[1:]))
        return
    print('Type a sentence, or q to quit.')
    try:
        while True:
            sentence = input('> ').strip()
            if sentence.lower() in ('', 'q'):
                return
            report(sorter, sentence)
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == '__main__':
    main()
