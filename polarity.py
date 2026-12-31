"""Polarity: is a sentence plus or minus, and which words flip it?

    python polarity.py "I don't think nobody came."    the sign of each clause, and why
    python polarity.py --chart "She is not unhappy."   the same as a Mermaid flowchart
    python polarity.py --rules                         the ruleset
    python polarity.py --page                          write POLARITY.md, with its diagrams
    python polarity.py                                 type sentences one at a time

A plain clause is plus. Words such as not, never and nobody are NOT gates: each one flips the
sign, so two of them cancel. The sign is about grammar, not about good and bad: "He lost" is
plus, and "He did not lose" is minus.

It works on short, plain sentences. A clause that starts with who, which or that inside another
one is read as part of it.
"""
import argparse
from collections import namedtuple

import sentence_sorter as sorter
import word_engine as engine
from logic_gates import (Ask, Chart, answer, ask_chart, cases, facts, follow, gate_chart,
                         read_thought)
from word_bonds import base_verb

Rule = namedtuple('Rule', 'name words does')
RULES = (
    Rule('PLUS', '', 'A plain clause is +. It says that something is so.'),
    Rule('FLIP', "not, n't, never, no, nobody, nothing, nowhere, none, neither, nor",
         'A NOT gate. Each one turns + into - and - into +.'),
    Rule('ALMOST', 'hardly, scarcely, barely, rarely, seldom, few',
         'These flip the grammar too, but they mean "almost not".'),
    Rule('CANCEL', '', 'Count the flips in one clause. An even count is +, an odd count is -.'),
    Rule('INSIDE', 'un-, in-, dis-, non-, -less, without',
         'These flip one word or phrase, and leave the sign of the clause alone.'),
    Rule('SHARE', 'not (A or B), not (A and B)',
         'Not (A or B) means neither one. Not (A and B) means at least one is missing.'),
    Rule('PASS', 'think, believe, suppose, expect, guess, imagine',
         'A flip on these verbs passes into the clause they hold, and the two signs multiply.'),
    Rule('TURN', 'but, although, though, whereas',
         'These like opposite poles: + with -. And joins like with like.'),
    Rule('TAG', "isn't it? do you?", 'A tag checks a statement by taking the opposite sign.'),
    Rule('PARTNER', 'any, ever, yet, at all; already, too',
         'Any, ever, yet and at all go with a flip or a question. Already and too go with +.'),
    Rule('OPEN', 'questions', 'A question has no sign until it is answered: yes is +, no is -.'),
    Rule('SKIP', 'no doubt, no wonder, no matter, not only, nothing but',
         'Fixed phrases. The flip word in them does not flip.'),
)
FLIPS = set('not never no nobody nothing nowhere none neither nor'.split())
ALMOST = set('hardly scarcely barely rarely seldom few'.split())
SKIPS = {('no', 'doubt'), ('no', 'wonder'), ('no', 'matter'), ('not', 'only'), ('nothing', 'but')}
RAISE = set('think believe suppose expect guess imagine'.split())
HOLD = RAISE | set('know say hope see hear feel tell wish mean remember forget'.split())
TURN = set('but although though whereas'.split())
WANT_FLIP = set('any anyone anybody anything anywhere anymore ever yet'.split())
FREE = set('''can could may might will would should must if unless before than whether without
           too only every'''.split())      # near these words, any and ever are fine in a + clause
SUBJECTS = set('''i you he she it we they this that these those there everyone everybody everything
               someone somebody something nobody nothing none'''.split())
NOT_INSIDE = set('''discover discuss display distance disease dispatch dispose distill district
                 regardless nevertheless nonetheless unless bless'''.split())
Clause = namedtuple('Clause', 'joiner words end')

DECIDE = Ask('Is it a question?', 'Open: the answer gives the sign',
             Ask('Does it have a flip?',
                 Ask('Is the count of flips even?', 'Plus: the flips cancel', 'Minus'),
                 'Plus'))
SIGNS = {'Open': '?', 'Plus': '+', 'Minus': '-'}
WIRES = {     # the same rules as logic gates
    'clause is minus': 'first flip xor second flip',
    'meaning is turned': 'first flip xor second flip xor flip inside a word'}
JOINS = {
    'but fits': 'one side is minus xor other side is minus',
    'and fits': 'not (one side is minus xor other side is minus)'}
SHARED = ({'no tea and no milk': 'not (tea or milk)', 'the same thing': 'not tea and not milk'},
          {'tea or milk is missing': 'not (tea and milk)', 'the same thing': 'not tea or not milk'})
WORKFLOW = (    # (box, kind, [(where the arrow goes, its label)])
    ('A sentence', 'fact', [(1, '')]),
    ('Split it into clauses', 'step', [(2, '')]),
    ('Find the flips in each clause', 'step', [(3, '')]),
    ('Is it a question?', 'ask', [(4, 'yes'), (5, 'no')]),
    ('Open', 'result', []),
    ('Is the count of flips even?', 'ask', [(6, 'yes, or none'), (7, 'no')]),
    ('Plus', 'result', [(8, '')]),
    ('Minus', 'result', [(8, '')]),
    ('Is the clause held by think or believe?', 'ask', [(9, 'yes'), (10, 'no')]),
    ('Multiply the two signs', 'step', [(10, '')]),
    ('Check the joining word, the tag and the partners', 'step', [(11, '')]),
    ('The sign of each clause, and why', 'result', []),
)
EXAMPLES = ('The king is safe.', 'The king is not safe.', "I don't think nobody came.",
            'She is not unhappy.', 'Nobody never lies.', 'He hardly ever sleeps.',
            'He left without his hat.', "I don't want tea or milk.",
            "The rook moved, but the king didn't.", "You are ready, aren't you?",
            'Did anyone call?', 'There is no doubt.')


def low(word):
    return word.text.lower()


def real_verb(words):
    return any(word.type == 'verbs' for word in words)


def starts_held(words, i):
    """Whether the verb at i holds a clause that starts right after it: I think | she won."""
    if words[i].type != 'verbs' or base_verb(words[i]) not in HOLD or i + 1 >= len(words):
        return False
    after = words[i + 1]
    doer = (low(after) in SUBJECTS or low(after) == 'no'
            or after.type in ('determiners', 'nouns') or after.group == 'subject')
    stop = next((j for j in range(i + 1, len(words))
                 if words[j].type in ('mark', 'conjunctions')), len(words))
    return doer and real_verb(words[i + 2:stop])


def clauses(text, lists=sorter.Sorter()):
    """Split a text into clauses, each with the word that joined it and its end mark."""
    words, found, now, joiner = lists.label(text), [], [], ''

    def close(end=''):
        if now:
            found.append(Clause(joiner, list(now), end))
            now.clear()
        elif end and found:
            found[-1] = found[-1]._replace(end=end)

    for i, word in enumerate(words):
        stop = next((j for j in range(i + 1, len(words)) if words[j].type == 'mark'
                     and words[j].text != ','), len(words))
        rest = words[i + 1:stop]
        if word.type == 'mark':
            if word.text != ',':
                close(word.text)
                joiner = ''
            elif len(now) == 1 and low(now[0]) in ('no', 'yes'):
                now.clear()                                  # a reply: No, I am ready.
            elif real_verb(now) and real_verb(rest):
                close(',')
                joiner = ''
            continue
        if word.type == 'conjunctions' or low(word) == 'but':
            pair = low(word) == 'nor' and any(low(w) == 'neither' for w in now)
            fixed = low(word) == 'but' and i and low(words[i - 1]) == 'nothing'
            both = (real_verb(now) or not now) and real_verb(rest)
            if not pair and not fixed and rest and (both or (low(word) == 'but' and now)):
                close()
                joiner = low(word)
                continue
        now.append(word)
        if starts_held(words, i):
            close()
            joiner = 'that'
    close()
    return found


def flips(clause):
    """The words that flip this clause."""
    found = ['nor'] if clause.joiner == 'nor' else []
    lows = [low(word) for word in clause.words]
    for i, word in enumerate(lows):
        after = lows[i + 1] if i + 1 < len(lows) else ''
        if word not in FLIPS | ALMOST or (word, after) in SKIPS:
            continue
        if word == 'nor' and 'neither' in lows[:i]:
            continue                                         # neither ... nor is one flip
        if word == 'few' and i and lows[i - 1] in ('a', 'the', 'quite'):
            continue
        found.append(word)
    return found


def inside(clause):
    """Words that are flipped by a part of their own, and phrases with without."""
    found = []
    for i, word in enumerate(clause.words):
        text = low(word)
        if text == 'without':
            found.append(' '.join(w.text for w in clause.words[i:i + 3]))
            continue
        if not text.isalpha() or text in NOT_INSIDE or text in FLIPS:
            continue
        split = (engine.take_apart(text) or [None])[0]
        if split is None or split.root not in engine.roots():
            continue
        kinds = engine.roots()[split.root]
        front = split.prefixes[0] if split.prefixes else ''
        if ('less' in split.suffixes or front == 'non' or front == 'dis'
                or front in ('un', 'in') and engine.ADJECTIVE in kinds
                or front == 'un' and split.suffixes[:1] == ('ed',)):
            found.append(word.text)
    return found


def decide(count, question=False):
    """Follow the same questions as the decision chart."""
    on = {ask for ask, yes in (('Is it a question?', question), ('Does it have a flip?', count),
                               ('Is the count of flips even?', count % 2 == 0)) if yes}
    return follow(DECIDE, on)


def sign(result):
    return SIGNS[result.split(':')[0]]


def is_tag(clause):
    """aren't you, does she: a helping verb, perhaps not, and a pronoun."""
    words = [word for word in clause.words if low(word) != 'not']
    return (clause.end == '?' and len(words) == 2 and words[0].type == 'verbs'
            and words[1].type == 'pronouns')


def shared(clause):
    """What a flip does to a pair: not tea or milk."""
    lows = [low(word) for word in clause.words]
    first = next((i for i, word in enumerate(lows) if word in ('not', 'never', 'no')), None)
    if first is None:
        return None
    for i in range(first + 2, len(lows) - 1):
        if clause.words[i].type == 'conjunctions' and lows[i] in ('or', 'and'):
            pair = [clause.words[i - 1].text, clause.words[i + 1].text]
            if lows[i] == 'or':
                return 'not ({} or {}) = neither one'.format(*pair)
            return 'not ({} and {}) = at least one is missing, perhaps only one'.format(*pair)
    return None


def partners(clause, mark, count):
    lows = [low(word) for word in clause.words]
    if mark == '+' and not count and clause.joiner not in FREE and not FREE & set(lows):
        odd = [word for word in lows if word in WANT_FLIP and word != lows[0]]
        if 'at all' in ' '.join(lows):
            odd.append('at all')
        if odd:
            return '"{}" usually needs a flip or a question near it'.format(odd[0])
    if mark == '-' and (lows[-1] == 'too' or 'already' in lows):
        word, swap = ('too', 'either') if lows[-1] == 'too' else ('already', 'yet')
        return 'with a flip, "{}" usually becomes "{}"'.format(word, swap)
    return None


Reading = namedtuple('Reading', 'clause flips inside mark why notes')


def read(text):
    """Every clause with its flips, its sign and what the rules say about it."""
    found = []
    parts = clauses(text)
    for i, clause in enumerate(parts):
        after = parts[i + 1:]
        ends = next((c.end for c in [clause] + after if c.end and c.end != ','), '')
        tag = is_tag(clause) and i > 0 and found[-1].clause.end == ','
        tagged = len(after) == 1 and is_tag(after[0]) and clause.end == ','
        turned, notes = flips(clause), []
        result = decide(len(turned), ends == '?' and not tag and not tagged)
        mark, before = sign(result), found[-1] if found else None
        if len(turned) == 2 and mark == '+':
            notes.append(('CANCEL', 'two flips make +. In many dialects they make one strong no '
                                    'instead'))
        if set(turned) & ALMOST:
            notes.append(('ALMOST', '"{}" means almost not'.format(
                next(word for word in turned if word in ALMOST))))
        hidden = inside(clause)
        if hidden:
            both = mark == '-' and len(hidden) == 1
            notes.append(('INSIDE', ', '.join(hidden) + (
                ': with the flip outside, the meaning leans back to +' if both
                else ': flipped, but the clause is still {}'.format(mark))))
        for name, note in (('SHARE', shared(clause)),
                           ('PARTNER', partners(clause, mark, len(turned)))):
            if note:
                notes.append((name, note))
        if before and tag:
            notes.append(('TAG', 'the statement is {}, the tag is {}: {}'.format(
                before.mark, mark, 'opposite, as a check should be' if before.mark != mark
                else 'the same, which shows interest or surprise')))
        elif before and '?' not in (before.mark, mark):
            holder = [base_verb(w) for w in before.clause.words if w.type == 'verbs']
            if clause.joiner == 'that' and holder and holder[-1] in RAISE and before.mark == '-':
                notes.append(('PASS', '- times {} = {}: "{}" passes its flip on'.format(
                    mark, '+' if mark == '-' else '-', holder[-1])))
            elif clause.joiner in TURN:
                notes.append(('TURN', '"{}" joins {} with {}: {}'.format(
                    clause.joiner, before.mark, mark, 'opposite poles' if before.mark != mark
                    else 'the same sign, so the contrast is in the meaning')))
        found.append(Reading(clause, turned, hidden, mark, result, notes))
    return found


def words_of(clause):
    return ' '.join(word.text for word in clause.words)


def say(name, text):
    print('  {:<9} {}'.format(name, text))


def show(text):
    readings = read(text)
    if not readings:
        print('  There is no clause to read.')
        return
    for i, reading in enumerate(readings):
        if i:
            print()
        joiner = reading.clause.joiner
        print('  [{}] {}{}'.format(reading.mark, joiner + ' ... ' if joiner else '',
                                   words_of(reading.clause)))
        say('FLIPS', ', '.join(reading.flips) or 'none')
        say('SIGN', reading.why)
        for name, note in reading.notes:
            say(name, note)


def view(text):
    """One line for String Define."""
    readings = read(text)
    return ', '.join('{} {}'.format(r.mark, '({})'.format(', '.join(r.flips)) if r.flips
                                    else '').strip() for r in readings)


# ---- diagrams

ENDS = {'fact': ('(["', '"])'), 'gate': ('{{"', '"}}'), 'ask': ('{"', '"}'),
        'result': ('["', '"]'), 'step': ('["', '"]')}


def chart(text):
    """Each clause goes through one NOT gate for every flip, and comes out with its sign."""
    drawing = Chart('LR')
    for reading in read(text):
        at = drawing.node(words_of(reading.clause), 'fact', ENDS['fact'])
        mark = '+'
        for word in reading.flips:
            gate = drawing.node('NOT: ' + word, 'gate', ENDS['gate'])
            drawing.link(at, gate, mark)
            at, mark = gate, '-' if mark == '+' else '+'
        end = drawing.node(reading.why, 'result', ENDS['result'])
        drawing.link(at, end, mark if reading.mark != '?' else '')
    return drawing.write()


def workflow_chart():
    drawing = Chart('TD')
    names = [drawing.node(text, 'gate' if kind == 'step' else kind, ENDS[kind])
             for text, kind, _ in WORKFLOW]
    for name, (_, _, arrows) in zip(names, WORKFLOW):
        for to, label in arrows:
            drawing.link(name, names[to], label)
    return drawing.write()


def same(first, second):
    """Whether two thoughts agree in every case."""
    first, second = read_thought(first), read_thought(second)
    return all(answer(first, on) == answer(second, on) for on in cases(facts(first, second)))


def wired(rules):
    return gate_chart({result: read_thought(text) for result, text in rules.items()})


def page():
    """POLARITY.md: the workflow, the decision, the gates and the ruleset."""
    out = ['# Polarity', '',
           'Is a sentence plus or minus, and which words flip it? `polarity.py` writes this page: '
           '`python polarity.py --page > POLARITY.md`', '',
           'The sign is about grammar, not about good and bad. *He lost* is plus, and *He did not '
           'lose* is minus.', '',
           '## Workflow', '', 'What the program does with a sentence, from start to end.', '',
           workflow_chart(), '',
           '## Decision', '', 'How one clause gets its sign. The program follows this chart.', '',
           ask_chart(DECIDE), '',
           '## Logic gates', '',
           'Each flip is a NOT gate, so two flips in a row cancel. For two flips together that is '
           'an XOR gate: minus when exactly one is on. The first drawing is about one clause, and '
           'the second about the word that joins two.', '',
           wired(WIRES), '', wired(JOINS), '',
           '## Shared flips', '',
           'One flip over a pair can be written as two flips. The gates in each drawing agree in '
           'every case.', '']
    for rules in SHARED:
        if not same(*rules.values()):
            raise AssertionError(rules)
        out += [wired(rules), '']
    out += ['## Ruleset', '', '| Rule | Words | What it does |', '| --- | --- | --- |']
    out += ['| {} | {} | {} |'.format(*rule) for rule in RULES]
    out += ['', '## Examples', '', '| Sentence | Signs | Flips |', '| --- | --- | --- |']
    for text in EXAMPLES:
        readings = read(text)
        out.append('| {} | {} | {} |'.format(
            text, ' and '.join('`{}`'.format(r.mark) for r in readings),
            ', '.join(word for r in readings for word in r.flips) or 'none'))
    return '\n'.join(out)


def show_rules():
    for rule in RULES:
        print('  {:<8} {}'.format(rule.name, rule.does))
        if rule.words:
            print('  {:<8} {}'.format('', rule.words))


def play():
    print('Type a sentence to see its signs, "rules" for the ruleset, or q to stop.')
    while True:
        try:
            text = input('\nSentence: ').strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if text.lower() in ('', 'q', 'quit'):
            return
        show_rules() if text.lower() == 'rules' else show(text)


def main():
    parser = argparse.ArgumentParser(description='Find the polarity of a sentence.')
    parser.add_argument('sentence', nargs='*', help='a sentence in quotes')
    parser.add_argument('--chart', action='store_true', help='write it as a Mermaid flowchart')
    parser.add_argument('--rules', action='store_true', help='show the ruleset')
    parser.add_argument('--page', action='store_true', help='write POLARITY.md')
    args = parser.parse_args()
    text = ' '.join(args.sentence)
    if args.page:
        print(page())
    elif args.rules:
        show_rules()
    elif text:
        print(chart(text)) if args.chart else show(text)
    else:
        play()


if __name__ == '__main__':
    main()
