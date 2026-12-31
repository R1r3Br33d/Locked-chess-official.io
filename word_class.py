"""Word Class: find the class of any word, and practise all nine.

    python word_class.py crane lift laughed        name the class of each word
    python word_class.py                           a quiz: 2 rounds of 5 words, for ore
    python word_class.py --rounds 4                a longer quiz
    python word_class.py --crane                   lift the classes you have missed
    python word_class.py --classes                 what each class does

A word can have more than one class: "lift" is a noun in "a lift" and a verb in "they lift".
Here you see every class I know for the word. For words in a sentence, use sentence_sorter.py.

Words come from the lists in english/ and the parts in word_engine.py. A class marked ? is a
guess, from the word's ending or because it looks like a name.

In the quiz, a class you miss sinks a level. After each round the crane gives you an extra
word from your lowest class, and lifts it a level if you get it right first time.
"""
import argparse
import random
from collections import Counter, namedtuple
from difflib import get_close_matches

import sentence_sorter as sorter
import word_engine as words
from cube_quest import CLASSES, PURSE_FILE, Purse, depth, positive, show_crane

# What each class does, and the ore it pays. The ore follows the question the class answers.
CLASS = {
    'noun': ('names a person, place, thing or idea', 'nickel'),
    'pronoun': ('stands in for a noun', 'gold'),
    'determiner': ('comes before a noun to say which one or how many', 'nickel'),
    'adjective': ('describes a noun', 'nickel'),
    'verb': ('shows an action or a state', 'tungsten'),
    'adverb': ('says how, when, how often or how much', 'mercury'),
    'preposition': ('links a noun to the rest of the sentence', 'titanium'),
    'conjunction': ('joins words or sentences', 'silver'),
    'interjection': ('is a short cry, greeting or reply', 'gold')}
FOLDER = {kind + 's': kind for kind in CLASS}   # the folders in english/

# Quiz sentences. Each one leaves room for only one class, and lists the words that fit it.
SENTENCES = (
    ('noun', 'We talked about the {}.',
     'apple board book chair clock coin cube door game hammer key lamp map phone rock ship table '
     'tree window crane'),
    ('noun', 'The {} looks different in the rain.',
     'beach bridge city forest garden hospital house island market mountain park river road '
     'school street village'),
    ('noun', 'The {} told us a story.',
     'artist child doctor driver enemy farmer king leader mother player queen sister teacher'),
    ('noun', 'They wrote a poem about {}.', 'beauty courage freedom justice luck peace truth'),
    ('verb', 'They will {} it soon.',
     'attack break bring build buy catch close cut draw drink eat find finish lift open protect '
     'push save send start take use win write'),
    ('verb', 'We might {} tomorrow.', 'arrive climb come escape fall go laugh leave run swim wait'),
    ('adjective', 'She picked the {} box.', 'black blue brown gray green maroon pink red white'),
    ('adjective', 'That {} hill is far away.', 'big enormous huge large little small tall tiny'),
    ('adjective', 'The child was {}.', 'afraid angry brave calm happy lonely nervous proud sad'),
    ('adjective', 'They chose the {} one.',
     'bad clean dirty easy good heavy quiet safe strong weak wrong wacky'),
    ('adverb', 'He closed the door {}.', 'carefully easily gently loudly quickly quietly slowly'),
    ('adverb', 'I {} eat breakfast there.',
     'always never often rarely seldom sometimes usually'),
    ('adverb', 'The soup was {} hot.', 'barely extremely quite rather too very'),
    ('preposition', 'The cat slept {} the box.',
     'above behind below beside in inside near on outside under'),
    ('preposition', 'They walked {} the bridge.', 'across along from onto to toward'),
    ('preposition', 'She left {} her coat.', 'with without'),
    ('conjunction', 'We stayed home {} it was raining.', 'because since as'),
    ('conjunction', 'We will go {} it rains.', 'if unless'),
    ('conjunction', 'She kept running {} she was tired.', 'although though'),
    ('conjunction', 'She was tired, {} she kept running.', 'but yet'),
    ('conjunction', 'You can have soup {} salad.', 'and or'),
    ('pronoun', 'I think {} is outside.',
     'everybody everyone nobody nothing somebody someone something'),
    ('pronoun', 'The dog followed {}.', 'her him it me them us you'),
    ('pronoun', 'Yesterday {} went home.', 'he she they we you'),
    ('pronoun', 'That seat is {}.', 'hers his mine ours theirs yours'),
    ('determiner', 'She found {} key.', 'a the'),
    ('determiner', 'I like {} song.', 'that this'),
    ('determiner', 'We walked past {} house.', 'her his my our their your'),
    ('determiner', 'She has {} books.',
     'few many more no several some two three four five six seven eight nine ten'),
    ('interjection', '"{}!" she shouted.', 'aha hooray oh ouch ugh wow yay'),
    ('interjection', '"{}!" he called across the street.', 'bye goodbye hello hey hi'))

# Grammar books disagree about these pairs, so the quiz never offers one against the other.
CLOSE = {'determiner': ('adjective', 'pronoun'), 'adjective': ('determiner',),
         'pronoun': ('determiner', 'noun')}

Found = namedtuple('Found', 'classes why guessed')


def a(kind):
    return ('an ' if kind[0] in 'aeiou' else 'a ') + kind


def in_order(kinds):
    return [kind for kind in CLASSES if kind in kinds]


def parts_text(split):
    return ' + '.join([p + '-' for p in split.prefixes] + [split.root]
                      + ['-' + s for s in split.suffixes])


def classify(word, lists=sorter.Sorter()):
    """Every class I know for a word, how I know, and whether it is a guess."""
    low = word.lower().replace('\u2019', "'")
    kinds = {FOLDER[folder] for folder, _ in lists.words.get(low, [])}
    kinds |= words.roots().get(low, set()) & set(CLASS)
    if kinds:
        why = 'on my lists'
        for base, folders in sorter.bases(low):     # such as "left", which is also from leave
            more = {FOLDER[f] for f, _ in lists.words.get(base, []) if f in folders} - kinds
            if more:
                kinds |= more
                why += ', and a form of ' + base
        return Found(in_order(kinds), why, False)
    for base, folders in sorter.bases(low):
        kinds = {FOLDER[f] for f, _ in lists.words.get(base, []) if f in folders}
        if kinds:
            return Found(in_order(kinds), 'a form of ' + base, False)
    if len(low) == 1 or not low.replace(' ', '').isalpha():
        return Found([], 'not a word I can read', True)
    if word[:1].isupper():
        return Found(['noun'], 'looks like a name', True)
    split, guessed = words.take_apart(low)
    built = words.build(*split)
    if not guessed and (split.prefixes or split.suffixes) and built.text == low:
        return Found(in_order(built.kinds), parts_text(split), False)
    near = get_close_matches(low, known(), n=1, cutoff=0.85)
    if near:
        return Found(classify(near[0]).classes, 'did you mean {}?'.format(near[0]), True)
    if split.suffixes:
        kinds = {kind for use in words.SUFFIXES[split.suffixes[-1]][1] for kind in use.makes}
        return Found(in_order(kinds), 'from its ending, -' + split.suffixes[-1], True)
    return Found(['noun'], 'not on my lists', True)


def known():
    """Words long enough to spot a misspelling of."""
    found = set(sorter.load()) | set(words.roots())
    found |= {leaf.text for tree in words.leaves().values() for leaf in tree.values()}
    return sorted(word for word in found if len(word) > 4)


def read_words(texts):
    """Split into words, keeping a name such as Los Angeles together."""
    listed, found, after_name = sorter.load(), [], False
    for text in ' '.join(texts).split():
        word = text.strip('.,;:!?"()[]{}')
        if not word:
            continue
        name = word[0].isupper() and word.lower() not in listed
        if name and after_name:
            found[-1] += ' ' + word
        else:
            found.append(word)
        after_name = name and text[-1] not in '.,;:!?'
    return found


def show_words(texts):
    found = [(word, classify(word)) for word in read_words(texts)]
    if not found:
        raise SystemExit('Type some words, such as: python word_class.py crane lift laughed')
    wide = max(len(word) for word, _ in found) + 2
    kinds = [', '.join(f.classes) + ' ?' * f.guessed if f.classes else '-' for _, f in found]
    for (word, f), text in zip(found, kinds):
        print('{}{}{}'.format(word.ljust(wide), text.ljust(max(map(len, kinds)) + 2), f.why))
    count = Counter(kind for _, f in found for kind in f.classes)
    print('\nBy class: ' + (', '.join('{} {}'.format(k, count[k]) for k in CLASSES if count[k])
                             or 'none'))
    if any(f.guessed and f.classes for _, f in found):
        print('? = a guess')


def show_classes():
    for kind in CLASSES:
        does, ore = CLASS[kind]
        examples = [w for k, _, fits in SENTENCES if k == kind for w in fits.split()[:1]][:4]
        print('{:<14}{:<51}{:<10}{}'.format(kind, does, ore, ', '.join(examples)))


def make_question(kind, rng):
    """A sentence with one word marked, and four classes to choose from."""
    _, sentence, fits = rng.choice([s for s in SENTENCES if s[0] == kind])
    word = rng.choice(fits.split())
    shown = word.capitalize() if sentence.startswith('"') else word
    wrong = [k for k in CLASSES if k != kind and k not in CLOSE.get(kind, ())]
    options = [kind] + rng.sample(wrong, 3)
    rng.shuffle(options)
    return word, sentence.format('[' + shown + ']'), options


def ask(kind, rng, purse):
    """Repeat a question until it is solved. Return True if the first answer was right."""
    word, sentence, options = make_question(kind, rng)
    print('\n{}\nWhich class is [{}]?'.format(sentence, word))
    for letter, option in zip('abcd', options):
        print('  {}) {}'.format(letter, option))
    first = True
    while True:
        answer = input('  Your answer (a-d, classes, q to quit): ').strip().lower()
        if answer == 'q':
            raise EOFError
        if answer == 'classes':
            show_classes()
            continue
        if len(answer) != 1 or answer not in 'abcd':
            print('  Please type a, b, c or d.')
            continue
        choice = options['abcd'.index(answer)]
        if choice == kind:
            break
        print('  Not that one: {} {}. Try again.'.format(a(choice), CLASS[choice][0]))
        first = False
    does, ore = CLASS[kind]
    print('  Correct: {} {}.'.format(a(kind), does)
          + (' You collect 1 {}.'.format(ore) if first else ''))
    if first:
        purse.gain(ore)
    return first


def lift(kind, rng, purse):
    print('\nPlatelet: lifting {}'.format(kind))
    if ask(kind, rng, purse):
        print('  ' + purse.lift(kind))
    else:
        print('  {} stays {}.'.format(kind, depth(purse.sunk[kind])))


def quiz(purse, rounds, rng):
    try:
        for number in range(1, rounds + 1):
            print('\nROUND {}'.format(number))
            for kind in rng.sample(CLASSES, 5):
                if not ask(kind, rng, purse):
                    purse.sink(kind)
            purse.load()
            if purse.lowest(CLASSES):
                lift(purse.lowest(CLASSES), rng, purse)
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')
    purse.load()
    show_crane(purse, CLASSES)


def run_crane(purse, rng):
    try:
        while purse.lowest(CLASSES):
            show_crane(purse, CLASSES)
            lift(purse.lowest(CLASSES), rng, purse)
            purse.load()
        show_crane(purse, CLASSES)
        print('\nEverything is level, so there is nothing to lift.')
    except (EOFError, KeyboardInterrupt):
        print('\nStopped. The crane remembers where you got to.')


def main():
    parser = argparse.ArgumentParser(description='Find and practise word classes.')
    parser.add_argument('words', nargs='*', help='words to name the class of')
    parser.add_argument('--rounds', type=positive, default=2,
                        help='quiz rounds of 5 words (default 2)')
    parser.add_argument('--crane', action='store_true', help='lift the classes you have missed')
    parser.add_argument('--classes', action='store_true', help='show what each class does')
    parser.add_argument('--purse', default=str(PURSE_FILE),
                        help='file that keeps your ore and the crane (default %(default)s)')
    parser.add_argument('--seed', type=int, help='repeat a particular quiz')
    args = parser.parse_args()
    if args.classes:
        show_classes()
    elif args.words:
        show_words(args.words)
    elif args.crane:
        run_crane(Purse(args.purse), random.Random(args.seed))
    else:
        quiz(Purse(args.purse), args.rounds, random.Random(args.seed))


if __name__ == '__main__':
    main()
