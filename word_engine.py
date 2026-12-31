"""Word Engine: build words from a prefix, a root and a suffix, or take words apart.

    python word_engine.py "un + happy + ness"     build a word
    python word_engine.py unhappiness             take a word apart
    python word_engine.py --tree help             draw a word's tree, using real words only
    python word_engine.py --tree                  name the parts of a tree, and the biggest trees
    python word_engine.py --grow help             list words the rules can make from a root
    python word_engine.py --parts                 list every prefix and suffix
    python word_engine.py                         type words one at a time

A prefix goes on the front of a root and a suffix goes on the end. To affix is to fasten one
on, and that is the step where spelling changes: happy + ness = happiness.

Roots come from the lists in english/ and elemental_english/, and from ROOTS below. A root
that isn't listed is guessed and marked with a question mark. The engine knows spelling rules,
not a dictionary, so it can build a word that nobody uses. Meanings are put together from the
parts, so the everyday meaning can differ.

The leaves on a tree are different: they come from word_parts/leaf.txt, a list of words that
were checked against WordNet. Add a line there to grow a new leaf.
"""
import argparse
import re
from collections import namedtuple
from functools import lru_cache
from pathlib import Path

from sentence_sorter import IRREGULAR as PAST_FORMS, PLURALS, load

NOUN, VERB, ADJECTIVE, ADVERB, PIECE = 'noun', 'verb', 'adjective', 'adverb', 'root'
KINDS = {'nouns': NOUN, 'verbs': VERB, 'adjectives': ADJECTIVE}
WORD_PARTS = Path(__file__).resolve().parent / 'elemental_english' / '0_core' / 'word_parts'
Use = namedtuple('Use', 'takes makes means')    # what it joins, the kinds it makes, a meaning


def uses(text):
    """Read 'noun>adjective full of {}; ...'. Without '>' the kind of word stays the same."""
    found = []
    for item in text.split(';'):
        kinds, means = item.strip().split(' ', 1)
        takes, _, makes = kinds.partition('>')
        found.append(Use(takes, tuple((makes or takes).split('/')), means))
    return found


# {} is the meaning so far. {ing}, {ed} and {s} change its first word to that form.
PREFIXES = {part: (meaning, uses(text)) for part, meaning, text in (
    ('anti', 'against', 'noun>adjective against {}; adjective against what is {}'),
    ('co', 'together', 'verb {} together; noun fellow {}'),
    ('con', 'together', 'root>verb {} together'),
    ('de', 'undo; down', 'root>verb {} down; verb undo the {ing}'),
    ('dis', 'not; the opposite; apart',
     'root>verb {} apart; adjective not {}; verb do the opposite of {ing}; noun lack of {}'),
    ('dys', 'bad, or faulty', 'noun faulty {}'),
    ('en', 'make, or put into', 'adjective>verb make {}; noun>verb put into {}'),
    ('ex', 'former; out', 'root>verb {} out; noun former {}'),
    ('fore', 'before', 'verb {} ahead of time; noun front {}'),
    ('in', 'not; in', 'root>verb {} in; adjective not {}'),
    ('inter', 'between', 'root>verb {} between; noun>adjective between {s}; '
                         'adjective {}, shared between them; verb {} with each other'),
    ('micro', 'very small', 'noun very small {}'),
    ('mid', 'middle', 'noun middle of the {}'),
    ('mis', 'wrongly', 'verb {} wrongly; noun wrong {}'),
    ('multi', 'many', 'adjective {} in many ways; noun>adjective with many {s}'),
    ('non', 'not', 'adjective not {}; noun something that is not {}'),
    ('out', 'more than', 'verb {} better than another'),
    ('over', 'too much', 'verb {} too much; adjective too {}; noun too much {}'),
    ('post', 'after', 'noun>adjective after the {}; adjective after what is {}'),
    ('pre', 'before', 'root>verb {} before; verb {} beforehand; noun>adjective before the {}'),
    ('pro', 'forward', 'root>verb {} forward'),
    ('re', 'again; back', 'root>verb {} back; verb {} again'),
    ('semi', 'half', 'adjective partly {}; noun half {}'),
    ('sub', 'under', 'root>verb {} under; noun lower {}; adjective below {}'),
    ('super', 'above', 'noun greater {}; adjective very {}'),
    ('trans', 'across', 'root>verb {} across'),
    ('un', 'not; undo', 'adjective not {}; verb undo the {ing}'),
    ('under', 'too little', 'verb {} too little; adjective not {} enough; noun lower {}'),
)}
SUFFIXES = {part: (meaning, uses(text)) for part, meaning, text in (
    ('able', 'can be done', 'verb>adjective possible to {}'),
    ('al', 'to do with', 'noun>adjective to do with {}'),
    ('dom', 'state or realm', 'adjective>noun state of being {}; noun realm of a {}'),
    ('ed', 'already happened', 'verb>verb/adjective {ed}'),
    ('en', 'make; made of', 'adjective>verb make {}; noun>adjective made of {}'),
    ('er', 'one that does; more', 'verb>noun person or thing that can {}; adjective more {}'),
    ('est', 'the most', 'adjective most {}'),
    ('ful', 'full of', 'noun>adjective full of {}; verb>adjective likely to {}'),
    ('hood', 'time or state', 'noun time or state of being a {}'),
    ('ic', 'to do with', 'noun>adjective to do with {}'),
    ('ing', 'happening now', 'verb>verb/noun/adjective {ing}'),
    ('ish', 'a little like', 'adjective a little {}; noun>adjective like a {}'),
    ('ist', 'person who', 'noun person working with {}; adjective>noun person who is {}'),
    ('ity', 'state', 'adjective>noun state of being {}'),
    ('ive', 'likely to', 'verb>adjective likely to {}'),
    ('ize', 'make', 'adjective>verb make {}; noun>verb turn into {}'),
    ('less', 'without', 'noun>adjective without {}; verb>adjective without {}'),
    ('ly', 'in this way', 'adjective>adverb in a way that is {}; noun>adjective like a {}'),
    ('ment', 'act or result', 'verb>noun act of {ing}'),
    ('ness', 'state', 'adjective>noun state of being {}'),
    ('ous', 'full of', 'noun>adjective full of {}'),
    ('s', 'more than one; he, she or it does', 'noun more than one {}; verb {s}'),
    ('ship', 'state', 'noun state of being a {}'),
    ('tion', 'act or result', 'verb>noun act of {ing}'),
    ('ward', 'toward', 'noun>adverb toward the {}'),
    ('y', 'like, or full of', 'noun>adjective full of, or like, {}'),
)}
OTHER_FORMS = {'im': 'in', 'il': 'in', 'ir': 'in', 'em': 'en', 'com': 'con', 'cor': 'con',
               'col': 'con', 'ation': 'tion', 'ion': 'tion', 'sion': 'tion', 'or': 'er',
               'es': 's', 'ible': 'able'}
LATIN = {'dict': 'say', 'duce': 'lead', 'ject': 'throw', 'mit': 'send', 'port': 'carry',
         'rupt': 'break', 'scribe': 'write', 'spect': 'look', 'struct': 'build',
         'tract': 'pull', 'vert': 'turn',      # these need a prefix to be a verb
         'form': 'shape', 'press': 'press'}     # these can also stand alone
ROOTS = {   # common roots that the starter lists don't have
    VERB: 'act add agree appear arrange bake believe change cook cover create dance depend '
          'design educate employ enjoy enter excite explore fear govern grow hunt inform invent '
          'invite judge kick lead lock manage measure meet mix pack paint pass perform permit '
          'prepare present prevent print read relate rest select sing sleep spell teach test '
          'tie train treat trust use visit wash wonder',
    NOUN: 'accident act art atom box care cloud color control cotton danger fame family fog '
          'fool friend fun ghost glass gold help hero home hope magic mass member mercy '
          'metal music nation nature neighbor noise order owner pain paper parent person '
          'plastic play point poison power profit rain region rest rust salt scholar silver '
          'skill sleep sorrow speed sport star sun thought time use value war week wind '
          'wonder wood wool worth year',
    ADJECTIVE: 'able aware bright certain common complete correct dark dear equal exact '
               'fair fit formal free fresh gentle honest human ill just kind lazy legal local '
               'loud mature moral normal patient perfect polite popular possible proper public '
               'rare real regular responsible rich rude secure sick simple smooth social soft '
               'stupid sudden thick tight usual visible warm wet wise'}

# Spelling

VOWELS = 'aeiou'
STRESSED = set('''abet abhor acquit admit allot annul beget begin commit compel concur confer
control defer deter dispel embed emit equip excel expel forbid forget format incur infer kidnap
occur omit overlap patrol permit prefer program propel rebel recur refer regret remit repel
submit transfer transmit unzip upset'''.split())
IN_FRONT = ('fore', 'mis', 'out', 'over', 're', 'un', 'under', 'up')     # as in out + run
UNCHANGED = set('bet burst cast cost cut hit hurt let put quit read set shut split spread'.split())
ES_AFTER_O = set('do echo go hero potato tomato torpedo undo veto'.split())
HARD_CH = set('epoch monarch patriarch stomach'.split())
VES = {'calf': 'calves', 'elf': 'elves', 'half': 'halves', 'knife': 'knives', 'leaf': 'leaves',
       'life': 'lives', 'loaf': 'loaves', 'self': 'selves', 'shelf': 'shelves',
       'thief': 'thieves', 'wife': 'wives', 'wolf': 'wolves'}
ODD = {(root, 's'): word for root, word in VES.items()}
ODD.update({(root, 's'): word for word, root in PLURALS.items()})
for form, base in PAST_FORMS.items():
    ODD.setdefault((base, 'ed'), form)      # the first form listed is the past
ODD.update({(base, 'ed'): form for base, form in (pair.split('=') for pair in '''
arise=arose awake=awoke be=was bear=bore beat=beat become=became begin=began bend=bent bid=bid
bind=bound bite=bit bleed=bled blow=blew breed=bred cling=clung creep=crept deal=dealt dig=dug
do=did feed=fed fight=fought flee=fled freeze=froze get=got grind=ground grow=grew hang=hung
have=had hide=hid keep=kept lay=laid lead=led lend=lent mean=meant meet=met ride=rode ring=rang
rise=rose seek=sought sell=sold shake=shook shine=shone shoot=shot shrink=shrank sing=sang
sink=sank sleep=slept slide=slid sling=slung spend=spent spin=spun spring=sprang steal=stole
stick=stuck sting=stung strike=struck swear=swore sweep=swept swing=swung teach=taught tear=tore
throw=threw undo=undid wake=woke wear=wore weep=wept wind=wound'''.split())})
ODD.update({(root, 'ed'): root for root in sorted(UNCHANGED)})
ODD.update({tuple(key.split('+')): word for key, word in (pair.split('=') for pair in '''
have+s=has be+ing=being person+s=people foot+s=feet tooth+s=teeth
goose+s=geese mouse+s=mice good+er=better good+est=best bad+er=worse bad+est=worst good+ly=well
whole+ly=wholly day+ly=daily public+ly=publicly argue+ment=argument
judge+ment=judgment awe+ful=awful wise+dom=wisdom move+tion=motion satisfy+tion=satisfaction
lie+er=liar beg+er=beggar visit+er=visitor invent+er=inventor fire+y=fiery
create+er=creator debate+er=debater govern+er=governor conquer+er=conqueror invest+er=investor
apply+able=applicable disaster+ous=disastrous labor+ous=laborious'''.split())})
TION = (    # (ending, what it becomes), tried in order
    ('scribe', 'scription'), ('ceive', 'ception'), ('duce', 'duction'), ('sume', 'sumption'),
    ('olve', 'olution'), ('quire', 'quisition'), ('pose', 'position'), ('pel', 'pulsion'),
    ('mit', 'mission'), ('vert', 'version'), ('cede', 'cession'), ('ply', 'plication'),
    ('fy', 'fication'), ('ate', 'ation'), ('pute', 'putation'), ('fute', 'futation'),
    ('ute', 'ution'), ('ete', 'etion'), ('quote', 'quotation'), ('note', 'notation'),
    ('ote', 'otion'), ('ade', 'asion'), ('ide', 'ision'), ('ode', 'osion'), ('ude', 'usion'),
    ('fuse', 'fusion'), ('vise', 'vision'), ('erse', 'ersion'), ('ulse', 'ulsion'),
    ('xtend', 'xtension'), ('tend', 'tention'), ('pend', 'pension'), ('hend', 'hension'),
    ('vent', 'vention'), ('gest', 'gestion'), ('hibit', 'hibition'), ('here', 'hesion'),
    ('plain', 'planation'), ('claim', 'clamation'), ('nounce', 'nunciation'),
    ('olish', 'olition'), ('oke', 'ocation'), ('ss', 'ssion'), ('ct', 'ction'),
    ('opt', 'option'), ('empt', 'emption'), ('rupt', 'ruption'))
IVE = (('end', 'ensive'), ('pt', 'ptive'), ('st', 'stive'))     # -ive follows TION otherwise
CHANGES = {     # other endings that change: {suffix: ((ending, what it becomes), ...)}
    'ity': (('ble', 'bility'), ('acious', 'acity'), ('guous', 'guity'), ('ous', 'osity')),
    'ous': (('ity', 'itous'), ('ion', 'ious'), ('ce', 'cious')),
    'ic': (('cracy', 'cratic'), ('macy', 'matic'), ('ism', 'istic'), ('ia', 'ic'),
           ('ma', 'matic')),
    'al': (('ence', 'ential'), ('ce', 'cial'), ('logy', 'logical'), ('nomy', 'nomical'),
           ('graphy', 'graphical'), ('a', 'al'))}
SAME = 'nothing changes'


def syllables(word):
    """A rough count: groups of vowels, without a silent e."""
    word = re.sub(r'(?<=[^aeiouyl])e$', '', word)
    return max(1, len(re.findall(r'[aeiouy]+', word)))


def after_consonant(word):
    """Whether the last letter follows a consonant."""
    return len(word) > 1 and word[-2] not in VOWELS


def without_front(verb):
    """outrun is run with something in front, so it changes the way run does."""
    for front in IN_FRONT:
        rest = verb[len(front):]
        if verb.startswith(front) and VERB in roots().get(rest, ()):
            return rest
    return verb


def doubles(root, suffix):
    if suffix not in ('able', 'ed', 'en', 'er', 'est', 'ing', 'ish', 'y'):
        return False
    if root in STRESSED:
        return not (suffix == 'able' and root.endswith('fer'))
    root = without_front(root)
    return bool(re.fullmatch(r'(?:[^aeiou]*|[^aeiou]*qu)[aeiou][bdfgklmnprstvz]', root))


def add_suffix(root, suffix, kind=None):
    """Return (the word, what changed). kind matters for -er, which joins two kinds."""
    if (root, suffix) in ODD:
        return ODD[root, suffix], 'an irregular word, learned by heart'
    base = without_front(root)
    if suffix == 'ed' and (base, suffix) in ODD:
        return root[:len(root) - len(base)] + ODD[base, suffix], 'follows ' + base
    if suffix == 's':
        if re.search('[^aeiou]man$', root) and not root.endswith(('german', 'norman')):
            return root[:-3] + 'men', '-man becomes -men'
        if root.endswith('sis'):
            return root[:-2] + 'es', '-sis becomes -ses'
        if re.fullmatch('[^aeiou]*u?[aeiou]z', root):
            return root + 'zes', 'the last z doubles'
        if root.endswith(('s', 'x', 'z', 'sh', 'ch')) and root not in HARD_CH:
            return root + 'es', '-s becomes -es after a hissing sound'
        if base in ES_AFTER_O:
            return root + 'es', '-s becomes -es'
        if root.endswith('y') and after_consonant(root):
            return root[:-1] + 'ies', 'y becomes ie'
        return root + 's', SAME
    if suffix in ('er', 'est') and kind == ADJECTIVE:
        long = syllables(root)
        if long > 2 or long == 2 and not root.endswith(('y', 'ow', 'le', 'er', 'et')):
            return ('more ' if suffix == 'er' else 'most ') + root, 'long, so a word goes in front'
    if suffix == 'er' and kind == VERB and root not in STRESSED and (
            syllables(root) > 1 or root in LATIN or root == 'act') and re.search(
                'ate$|ct$|[^aeiou]it$|(ib|ec)ute$', root):
        return re.sub('e$', '', root) + 'or', '-er becomes -or after some Latin endings'
    if suffix == 'able' and root.endswith('ate') and syllables(root) > 2:
        return root[:-3] + 'able', '-ate drops'
    if suffix in ('tion', 'ive'):
        for ending, change in (IVE + TION if suffix == 'ive' else TION):
            if root.endswith(ending):
                break
        else:
            ending, change = '', 'ation'
            if root.endswith(('e', 'y')):
                ending, change = root[-1], 'ation' if root[-1] == 'e' else 'iation'
        if suffix == 'ive':
            change = re.sub('ion$', 'ive', change)
        return root[:len(root) - len(ending)] + change, '-{} becomes -{}'.format(
            ending or suffix, change)
    if suffix[0] in VOWELS + 'y':
        return before_vowel(root, suffix)
    return before_consonant(root, suffix)


def before_vowel(root, suffix):
    """Join a suffix that starts with a vowel sound."""
    if doubles(root, suffix):
        return root + root[-1] + suffix, 'the last {} doubles'.format(root[-1])
    if root.endswith('ic') and suffix in ('ed', 'er', 'ing', 'y') and syllables(root) > 1:
        return root + 'k' + suffix, 'k keeps the c hard'
    for ending, change in CHANGES.get(suffix, ()):
        if root.endswith(ending):
            return root[:-len(ending)] + change, '-{} becomes -{}'.format(ending, change)
    if root.endswith('ie') and suffix == 'ing':
        return root[:-2] + 'ying', 'ie becomes y'
    if root.endswith('e'):
        if suffix[0] == 'e':
            return root + suffix[1:], 'one e is enough'
        if root.endswith(('ee', 'oe', 'ye')) and suffix != 'y':
            return root + suffix, SAME
        if root.endswith(('ce', 'ge')) and suffix[0] in 'ao' and suffix != 'al':
            return root + suffix, 'e stays to keep the {} soft'.format(root[-2])
        return root[:-1] + suffix, 'the silent e drops'
    if root.endswith('y') and after_consonant(root):
        if suffix in ('ic', 'ist', 'ity', 'ize') and syllables(root) > 2:
            return root[:-1] + suffix, 'y drops'
        if suffix[0] not in 'iy' and not (suffix == 'er' and syllables(root) == 1):
            return root[:-1] + 'i' + suffix, 'y becomes i'
    return root + suffix, SAME


def before_consonant(root, suffix):
    """Join a suffix that starts with a consonant."""
    if suffix == 'ly':
        if root.endswith(('true', 'due')):
            return root[:-1] + 'ly', 'the silent e drops'
        if root.endswith('le') and after_consonant(root[:-1]):
            return root[:-1] + 'y', '-le becomes -ly'
        if root.endswith('ll'):
            return root + 'y', 'one l is enough'
        if root.endswith('ic'):
            return root + 'ally', '-ly becomes -ally after -ic'
    if root.endswith('y') and after_consonant(root) and syllables(root) > 1 \
            and suffix in ('ful', 'less', 'ly', 'ment', 'ness'):
        return root[:-1] + 'i' + suffix, 'y becomes i'
    if root.endswith(suffix[0] * 2):
        return root + '-' + suffix, 'a hyphen stops three of the same letter'
    return root + suffix, SAME


def add_prefix(prefix, word, root_only=False):
    """Return (the word, what changed). root_only is for a Latin root such as port."""
    front = ''
    if word.startswith(('more ', 'most ')):
        front, word = word[:5], word[5:]
    joined, why = prefix + word, SAME
    first = word[0]
    if prefix in ('in', 'con', 'en') and first in 'bmp':
        joined, why = prefix[:-1] + 'm' + word, 'n becomes m before {}'.format(first)
    elif prefix in ('in', 'con') and first in 'lr':
        joined, why = prefix[:-1] + first + word, 'n becomes {0} before {0}'.format(first)
    elif prefix == 'ex' and not root_only:
        joined, why = 'ex-' + word, 'ex- keeps its hyphen'
    elif prefix == 'ex' and first == 's':
        joined, why = 'ex' + word[1:], 's drops after x'
    elif prefix == 'ex' and first in 'djlmrv':
        joined, why = 'e' + word, 'x drops before {}'.format(first)
    elif prefix == 'sub' and root_only and first == 'p':
        joined, why = 'sup' + word, 'b becomes p before p'
    elif prefix == 'sub' and root_only and word.startswith('sp'):
        joined, why = 'su' + word, 'b drops before sp'
    elif prefix == 'trans' and first == 's':
        joined, why = 'tran' + word, 'one s is enough'
    elif prefix[-1] == first and first in 'io':
        joined, why = prefix + '-' + word, 'a hyphen keeps the two {}s apart'.format(first)
    return front + joined, why


# Building

@lru_cache(maxsize=None)
def roots():
    """Every known root: {word: set of kinds}."""
    known = {}
    for word, places in load().items():
        kinds = {KINDS[kind] for kind, _ in places if kind in KINDS}
        if kinds:
            known.setdefault(word, set()).update(kinds)
    for kind, words in ROOTS.items():
        for word in words.split():
            known.setdefault(word, set()).add(kind)
    for word in (WORD_PARTS / 'root.txt').read_text(encoding='utf-8').split():
        if word not in LATIN and word not in known:
            known[word] = {VERB}
    for word in LATIN:
        known.setdefault(word, set()).add(PIECE)
    known['form'].add(VERB)
    known['press'].add(VERB)
    return known


PATIENT = set('in inter multi non semi super un'.split())  # these prefer to join adjectives
Word = namedtuple('Word', 'text kinds means steps notes')


def change_first(means, suffix):
    """Put the first word of a meaning into its -ing, -ed or -s form."""
    first, _, rest = means.partition(' ')
    return (add_suffix(first, suffix)[0] + ' ' + rest).strip()


def one_of(kinds):
    kinds = set(kinds)
    names = [k for k in (NOUN, VERB, ADJECTIVE, ADVERB, PIECE) if k in kinds]
    return ' or '.join({ADJECTIVE: 'an adjective', ADVERB: 'an adverb', PIECE: 'a Latin root'}.get(
        name, 'a ' + name) for name in names)


def fit(part, table, kinds):
    """(the Use of a prefix or suffix that joins one of these kinds, does it really fit)."""
    choices = table[part][1]
    for use in choices:
        if use.takes in kinds:
            return use, True
    return choices[0], not kinds


def build(prefixes, root, suffixes):
    """Join the parts. The meaning follows the order in which the parts fit each other."""
    kinds = set(roots().get(root, ()))
    means, notes, steps, text = LATIN.get(root, root), [], [], root

    def apply(part, table, shown):
        nonlocal kinds, means
        use, fits = fit(part, table, kinds)
        if not fits:
            notes.append('{} joins {}, not {}, so this may not be a word.'.format(
                shown, one_of(use.takes for use in table[part][1]), one_of(kinds)))
        forms = {form: change_first(means, form) for form in ('ing', 'ed', 's')
                 if '{%s}' % form in use.means}
        means, kinds = use.means.format(means, **forms), set(use.makes)
        return use

    waiting, later, fronts = list(reversed(prefixes)), list(suffixes), []
    while waiting or later:
        if waiting and not (later and waits(waiting[0], kinds, later)):
            prefix = waiting.pop(0)
            use = apply(prefix, PREFIXES, prefix + '-')
            fronts.append((prefix, use.takes == PIECE))
            continue
        suffix = later.pop(0)
        use = apply(suffix, SUFFIXES, '-' + suffix)
        before = text
        text, why = add_suffix(text, suffix, use.takes)
        steps.append((before, suffix, text, why))
    for prefix, root_only in fronts:
        before = text
        text, why = add_prefix(prefix, text, root_only)
        steps.append((prefix, before, text, why))
    return Word(text, kinds, re.sub(r'\ba (?=[aeiou])', 'an ', means), steps, notes)


def waits(prefix, kinds, later):
    """Whether a prefix joins after a suffix: un + (help + ful), but (re + use) + able."""
    takes = {use.takes for use in PREFIXES[prefix][1]}
    if takes & kinds & {ADJECTIVE, PIECE}:
        return False
    wanted = {ADJECTIVE} if prefix in PATIENT or not kinds else takes - kinds
    if takes & kinds and prefix not in PATIENT:
        return False
    for suffix in later:
        kinds = set(fit(suffix, SUFFIXES, kinds)[0].makes)
        if wanted & takes & kinds and suffix != 'ing':
            return True
    return False


# Taking apart

TAILS = ('', 'e', 'y', 'ie', 'le', 'ion', 'ous')     # endings that a suffix can cover up
FOLLOWS = {'s': (), 'est': (), 'ed': ('ly', 'ness'), 'ing': ('s', 'ly', 'ness')}
CLEAR = set('able ful hood ing ity less ly ment ness ous ship tion ed s ize'.split())
CLEAR_FRONT = set('anti inter micro mis multi non over semi super under'.split())
Split = namedtuple('Split', 'prefixes root suffixes')


@lru_cache(maxsize=None)
def bases(word, suffix):
    """Every spelling that gives this word when the suffix joins it."""
    found = [root for (root, end), odd in ODD.items() if end == suffix and odd == word]
    tries = {word[:cut] + tail for tail in TAILS
             for cut in range(max(1, len(word) - len(suffix) - 3), len(word))}
    changes = {'tion': TION, 'ive': IVE + tuple(
        (ending, re.sub('ion$', 'ive', change)) for ending, change in TION)}
    for ending, change in changes.get(suffix, CHANGES.get(suffix, ())):
        if word.endswith(change):
            tries.add(word[:-len(change)] + ending)
    if suffix == 'able':
        tries.add(word[:-4] + 'ate')
    for root in sorted(tries, key=lambda t: (len(t), t)):
        if len(root) > 1 and root not in found and any(
                add_suffix(root, suffix, use.takes)[0] == word for use in SUFFIXES[suffix][1]):
            found.append(root)
    return tuple(found)


def suffix_splits(word, most=4, after=None):
    yield word, ()
    if most:
        for suffix in SUFFIXES:
            if after and after not in FOLLOWS.get(suffix, SUFFIXES):
                continue
            for base in bases(word, suffix):
                if base != word:
                    for root, before in suffix_splits(base, most - 1, suffix):
                        yield root, before + (suffix,)


def prefix_splits(word, most=2):
    yield (), word
    if most:
        for prefix in PREFIXES:
            for cut in range(1, min(len(prefix) + 2, len(word) - 1)):
                for rest in (word[cut:], 's' + word[cut:]):
                    if word in (add_prefix(prefix, rest)[0], add_prefix(prefix, rest, True)[0]):
                        for before, root in prefix_splits(rest, most - 1):
                            yield (prefix,) + before, root


def take_apart(word):
    """(the best Split, is the root a guess). A word with no parts comes back whole."""
    known, best, whole = roots(), [], Split((), word, ())
    for prefixes, core in prefix_splits(word):
        for root, suffixes in suffix_splits(core):
            if root in known:
                built = build(prefixes, root, suffixes)
                if built.text == word and not built.notes and (
                        prefixes or known[root] != {PIECE}):
                    best.append(((len(prefixes), -len(suffixes), -len(root)),
                                 Split(prefixes, root, suffixes)))
    if best and not any(word in words.split() for words in ROOTS.values()):
        return min(best)[1], False
    if word in known or word in load():
        return whole, False
    best = []
    for prefixes, core in prefix_splits(word, 1):
        for root, suffixes in suffix_splits(core, 3):
            if (len(root) > 2 and syllables(root) and re.search('[aeiouy]', root)
                    and set(suffixes) <= CLEAR
                    and (suffixes or set(prefixes) <= CLEAR_FRONT and len(root) > 3)
                    and prefixes + suffixes and natural(root, suffixes)
                    and build(prefixes, root, suffixes).text == word):
                best.append(((-len(suffixes), len(prefixes), len(root)),
                             Split(prefixes, root, suffixes)))
    return (min(best)[1] if best else whole), True


def natural(root, suffixes):
    """Whether a guessed root looks like an English word."""
    if not re.search('[aeiouy]', re.sub('e$', '', root)) or re.search('[^bdfgkpstz]le$', root):
        return False
    if suffixes and suffixes[0] == 's' and root.endswith(('s', 'i', 'u')):
        return False
    if re.search(r'([^aeiouls])\1$|[^aeiouy](?:[cvz]|[^lrsn]l)$|[uvjq]$', root):
        return False
    if re.search(r'[aeiouy][cv]$', root) and not root.endswith('ic'):
        return False
    return not re.search(r'[^aeiou]{4}', root)


# Showing

def clean(part, table):
    part = part.strip('-').lower()
    return part if part in table else OTHER_FORMS.get(part, part)


def read_parts(text):
    """Read 'un + happy + ness' into a Split."""
    parts = [p.strip().lower() for p in text.split('+')]
    if not all(re.fullmatch(r"-?[a-z]+-?", p) for p in parts):
        raise ValueError('Write the parts with + between them, such as: un + happy + ness')

    def is_prefix(part):
        return clean(part, PREFIXES) in PREFIXES and not part.startswith('-')

    def is_suffix(part):
        return clean(part, SUFFIXES) in SUFFIXES and not part.endswith('-')

    places = [at for at, part in enumerate(parts) if '-' not in part
              and all(map(is_prefix, parts[:at])) and all(map(is_suffix, parts[at + 1:]))]
    if not places:
        raise ValueError('Only one part can be the root, with prefixes before it and suffixes '
                         'after it. Use --parts to see them all.')
    at = next((n for n in places if parts[n] in roots()), places[0])
    root = parts[at]
    prefixes = tuple(clean(part, PREFIXES) for part in parts[:at])
    suffixes = tuple(clean(part, SUFFIXES) for part in parts[at + 1:])
    if len(root) < 2:
        raise ValueError('The root needs at least two letters.')
    return Split(prefixes, root, suffixes)


def kinds_text(kinds):
    return ' or '.join(k for k in (NOUN, VERB, ADJECTIVE, ADVERB, PIECE) if k in kinds)


def show(split, guessed=False):
    known, wide = roots().get(split.root), max(10, len(split.root) + 3)
    for prefix in split.prefixes:
        print('PREFIX  {:<{}}{}'.format(prefix + '-', wide, PREFIXES[prefix][0]))
    print('ROOT    {:<{}}{}'.format(split.root + ('?' if not known else ''), wide, (
        kinds_text(known) + (', from Latin: ' + LATIN[split.root] if split.root in LATIN else '')
        ) if known else 'not in my lists' + (', so this is a guess' if guessed else '')))
    for suffix in split.suffixes:
        print('SUFFIX  {:<{}}{}'.format('-' + suffix, wide, SUFFIXES[suffix][0]))
    word = build(*split)
    if word.steps:
        print('\nAFFIX, fasten them on')
        for first, second, joined, why in word.steps:
            print('  {} + {} = {:<{}}{}'.format(first, second, joined, max(
                len(joined) + 2, 34 - len(first + second)), why))
        print('\nWORD    {}{}'.format(
            word.text, ' ({})'.format(kinds_text(word.kinds)) if word.kinds else ''))
        print('MEANS   ' + word.means)
    for note in word.notes:
        print('NOTE    ' + note)


def grow(root):
    """Every word made by one prefix or one suffix that fits the root."""
    made = []
    for prefix in PREFIXES:
        made.append((prefix + '-', build((prefix,), root, ())))
    for suffix in SUFFIXES:
        made.append(('-' + suffix, build((), root, (suffix,))))
    return [(part, word) for part, word in made if not word.notes]


def show_grown(root):
    if root not in roots():
        raise ValueError('"{}" is not in my lists, so I don\'t know which parts fit it.'.format(
            root))
    print('{} ({}) can grow into:'.format(root, kinds_text(roots()[root])))
    for part, word in grow(root):
        print('  {:<8}{:<20}{}'.format(part, word.text, word.means))
    print('These follow the rules, but most of them are not in use. Check a dictionary first.')


# Trees

TREE = (('ROOTS', 'the kinds of word it starts as, which decide what can grow'),
        ('TRUNK', 'the root word that everything grows from'),
        ('BRANCHES', 'the kinds of word the trunk grows into'),
        ('TWIGS', 'the prefixes and suffixes, each holding a leaf'),
        ('LEAVES', 'the finished words'),
        ('VEINS', 'the parts that run through a leaf and give it its meaning'))


@lru_cache(maxsize=None)
def leaves():
    """Every real word in leaf.txt: {root: {Split: Word}}."""
    trees = {}
    for line in (WORD_PARTS / 'leaf.txt').read_text(encoding='utf-8').splitlines():
        parts = line.split()
        if not parts:
            continue
        prefixes = tuple(part[:-1] for part in parts if part.endswith('-'))
        suffixes = tuple(part[1:] for part in parts if part.startswith('-'))
        root = [part for part in parts if '-' not in part]
        if len(root) != 1 or not (set(prefixes) <= set(PREFIXES)
                                  and set(suffixes) <= set(SUFFIXES)):
            raise SystemExit('leaf.txt has a line I can\'t read: {}'.format(line))
        split = Split(prefixes, root[0], suffixes)
        trees.setdefault(root[0], {})[split] = build(*split)
    return trees


def holds(leaf, bigger):
    """Whether one leaf is inside another: help + ful is inside un + help + ful + ly."""
    front, end = len(bigger.prefixes) - len(leaf.prefixes), len(leaf.suffixes)
    return (leaf != bigger and front >= 0 and bigger.prefixes[front:] == leaf.prefixes
            and bigger.suffixes[:end] == leaf.suffixes)


def grow_tree(root):
    """{leaf: the leaves that grow from it}. The trunk is the leaf with no twigs."""
    trunk = Split((), root, ())
    grown = {trunk: []}
    for leaf in sorted(leaves().get(root, {}), key=lambda l: len(l.prefixes + l.suffixes)):
        inside = [other for other in grown if holds(other, leaf)]
        grown[max(inside, key=lambda l: len(l.prefixes + l.suffixes))].append(leaf)
        grown[leaf] = []
    return grown


def twig(leaf, before):
    """The parts a leaf adds to the one it grows from."""
    front = len(leaf.prefixes) - len(before.prefixes)
    return ' '.join([p + '-' for p in leaf.prefixes[:front]]
                    + ['-' + s for s in leaf.suffixes[len(before.suffixes):]])


def main_kind(word):
    return kinds_text(word.kinds).split(' or ')[0]


def tree_lines(root, marked=None):
    """The branches of a tree as (picture, leaf, kind, veins)."""
    grown, words, lines = grow_tree(root), leaves().get(root, {}), []

    def draw(leaf, start, before):
        for n, new in enumerate(before, 1):
            last = n == len(before)
            word = words[new]
            veins = ' + '.join(new.prefixes + (root,) + new.suffixes)
            lines.append((start + ('└── ' if last else '├── ') + twig(new, leaf), word.text,
                          main_kind(word), veins + ('  <-' if word.text == marked else '')))
            draw(new, start + ('    ' if last else '│   '), grown[new])

    trunk = Split((), root, ())
    kinds = [kind for kind in (NOUN, VERB, ADJECTIVE, ADVERB)
             if any(main_kind(words[leaf]) == kind for leaf in grown[trunk])]
    for n, kind in enumerate(kinds, 1):
        last = n == len(kinds)
        lines.append((('└── ' if last else '├── ') + 'BRANCH ' + kind, '', '', ''))
        draw(trunk, '    ' if last else '│   ',
             [leaf for leaf in grown[trunk] if main_kind(words[leaf]) == kind])
    return lines


def show_tree(word):
    root = word if word in leaves() else take_apart(word)[0].root
    if root not in leaves():
        raise ValueError('No leaves for "{}" in my list yet. Use --grow {} to see what the rules '
                         'allow.'.format(root, root))
    kinds = roots()[root]
    print('ROOTS   ' + (kinds_text(kinds - {PIECE}) or 'none of its own, so it needs a prefix'))
    if root in LATIN:
        print('        from Latin: ' + LATIN[root])
    forms = [build((), root, (suffix,)).text for suffix, kind in (
        ('s', NOUN), ('s', VERB), ('ed', VERB), ('ing', VERB), ('er', ADJECTIVE),
        ('est', ADJECTIVE)) if kind in kinds and (suffix != 'er' or VERB not in kinds)]
    print('TRUNK   {}{}'.format(root, '  ({})'.format(', '.join(dict.fromkeys(forms)))
                                if forms else ''))
    lines = tree_lines(root, word)
    wide = [max(len(line[n]) for line in lines) + 2 for n in range(3)]
    print('{}{}{}VEINS'.format('TWIGS'.ljust(wide[0]), 'LEAVES'.ljust(wide[1]), ' ' * wide[2]))
    for line in lines:
        print((''.join(text.ljust(w) for text, w in zip(line, wide)) + line[3]).rstrip())


def show_forest():
    for name, meaning in TREE:
        print('{:<10}{}'.format(name, meaning))
    trees = sorted(leaves(), key=lambda root: (-len(leaves()[root]), root))
    print('\n{:,} leaves on {} trees. The biggest are:'.format(
        sum(map(len, leaves().values())), len(trees)))
    for root in trees[:10]:
        print('  {:<10}{} leaves'.format(root, len(leaves()[root])))


def show_parts():
    for title, table, shape in (('PREFIXES', PREFIXES, '{}-'), ('SUFFIXES', SUFFIXES, '-{}')):
        print(title)
        for part, (meaning, choices) in table.items():
            example = '; '.join('{} to {}'.format(
                'Latin root' if use.takes == PIECE else use.takes, use.makes[0])
                for use in choices)
            print('  {:<8}{:<34}{}'.format(shape.format(part), meaning, example))


def answer(text):
    if '+' in text:
        show(read_parts(text))
        return
    word = text.strip().lower()
    if not re.fullmatch(r"[a-z]+(?:-[a-z]+)*", word) or len(word) < 2:
        raise ValueError('Type one word, or parts with + between them.')
    split, guessed = take_apart(word)
    if split.prefixes or split.suffixes:
        show(split, guessed)
    elif guessed:
        print('{} is not in my lists, and I can\'t see any parts in it.'.format(word))
    else:
        print('{} is a root ({}). It has no parts to take off.'.format(
            word, kinds_text(roots()[word]) if word in roots() else 'a small word'))


def play():
    print('Type a word to take it apart, or parts to join, such as: un + happy + ness\n'
          'Type tree and a word to see its tree, grow and a root to see what the rules allow,\n'
          'parts to see every part, or q to quit.')
    while True:
        try:
            text = input('\nWord: ').strip()
        except (EOFError, KeyboardInterrupt):
            text = 'q'
        if text.lower() == 'q':
            print('\nStopped.')
            return
        try:
            if text.lower() == 'parts':
                show_parts()
            elif text.lower() == 'tree':
                show_forest()
            elif text.lower().startswith('tree '):
                show_tree(text[5:].strip().lower())
            elif text.lower().startswith('grow '):
                show_grown(text[5:].strip().lower())
            elif text:
                answer(text)
        except ValueError as error:
            print(error)


def main():
    parser = argparse.ArgumentParser(description='Build words from parts, or take them apart.')
    parser.add_argument('word', nargs='*',
                        help='a word, or parts in quotes, such as "un + happy + ness"')
    parser.add_argument('--tree', metavar='WORD', nargs='?', const='',
                        help='draw a word\'s tree, or name the parts of a tree')
    parser.add_argument('--grow', metavar='ROOT', help='list words the rules make from a root')
    parser.add_argument('--parts', action='store_true', help='list every prefix and suffix')
    args = parser.parse_args()
    try:
        if args.parts:
            show_parts()
        elif args.tree is not None:
            show_tree(args.tree.lower()) if args.tree else show_forest()
        elif args.grow:
            show_grown(args.grow.lower())
        elif args.word:
            answer(' '.join(args.word))
        else:
            play()
    except ValueError as error:
        parser.exit(1, '{}\n'.format(error))


if __name__ == '__main__':
    main()
