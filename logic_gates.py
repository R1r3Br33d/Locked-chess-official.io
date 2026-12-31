"""Logic Gates: turn a thought into gates, or check whether reasons lead to a ruling.

    python logic_gates.py "light and not matched"
    python logic_gates.py "if it rains then the ground is wet. it rains. so the ground is wet"
    python logic_gates.py --chart "light and not matched"    write it as a Mermaid flowchart
    python logic_gates.py --gates           show every gate and what it does
    python logic_gates.py --page            write REASONING.md, the page of flowcharts
    python logic_gates.py                   type thoughts one at a time

A fact is any group of words that is on (true) or off (false). Join facts with and, or, not,
xor, nand, nor, unless, "if ... then ...", "only if" and "if and only if". Brackets group them.
Without brackets, not goes first, then and, then xor, then or, then if.

An argument is two or more sentences, and the last one starts with so or therefore. The check
looks at every case, so it finds out whether the ruling follows from the reasons. It can't
tell whether the reasons themselves are true.
"""
import argparse
import re
from collections import namedtuple
from itertools import product

Gate = namedtuple('Gate', 'name inputs')    # a fact is a plain string
GATES = {   # name: (what it does, its answer for given inputs)
    'NOT': ('on when its input is off', lambda a: not a),
    'AND': ('on when both inputs are on', lambda a, b: a and b),
    'OR': ('on when at least one input is on', lambda a, b: a or b),
    'XOR': ('on when exactly one input is on', lambda a, b: a != b),
    'NAND': ('off only when both inputs are on', lambda a, b: not (a and b)),
    'NOR': ('on only when both inputs are off', lambda a, b: not (a or b)),
    'IF': ('off only when the first is on and the second is off', lambda a, b: not a or b),
    'IFF': ('on when both inputs match', lambda a, b: a == b),
}
LEVELS = (      # loosest first: {word: gate}
    {'iff': 'IFF'},
    {'if': 'IF', 'onlyif': 'IF', 'unless': 'OR'},
    {'or': 'OR', 'nor': 'NOR'},
    {'xor': 'XOR'},
    {'and': 'AND', 'but': 'AND', 'yet': 'AND', 'although': 'AND', 'though': 'AND', 'nand': 'NAND'},
)
JOINERS = {word for level in LEVELS for word in level} | {'not', 'then', '(', ')', ','}
ARTICLES = ('the', 'a', 'an')
MOST = 10           # facts in one thought; every extra fact doubles the cases
MOST_SHOWN = 5      # facts in a truth table, which then has 32 rows


def words(text):
    """Split a thought into joiners and facts."""
    text = text.lower().replace('\u2019', "'")
    if re.search(r'\bbecause\b', text):
        raise ValueError('"because" makes an argument. Write the reason first, then the ruling: '
                         'it rains. so it is wet')
    for old, new in ((r"\bcan't\b", 'can not'), (r"\bcannot\b", 'can not'),
                     (r"\bwon't\b", 'will not'), (r"n't\b", ' not'),
                     (r'\bif and only if\b', 'iff'), (r'\bonly if\b', 'onlyif'),
                     (r'\b(either|both|neither)\b', ' ')):
        text = re.sub(old, new, text)
    parts, fact = [], []

    def close():
        if fact:
            # "the king is not safe" is the fact "king is safe", turned off
            if fact.count('not') % 2:
                parts.append('not')
            kept = [w for w in fact if w != 'not']
            named = [w for w in kept if w not in ARTICLES] or kept
            parts.append(('fact', ' '.join(named)))
            fact.clear()

    for word in re.findall(r"[\w'-]+(?:\.\w+)*|\S", text):
        if word == 'not' and fact:
            fact.append(word)
        elif word in JOINERS:
            close()
            parts.append(word)
        elif re.match(r"[\w'-]", word):
            fact.append(word)
        else:
            raise ValueError('I can\'t read "{}" in a thought.'.format(word))
    close()
    return parts


class Reader:
    """Reads words into gates, loosest joiner first."""

    def __init__(self, text):
        self.parts, self.at = words(text), 0

    def next(self):
        return self.parts[self.at] if self.at < len(self.parts) else None

    def take(self, word=None):
        part = self.next()
        if part is None or (word and part != word):
            raise ValueError('{} is missing{}.'.format(
                '"{}"'.format(word) if word else 'A fact',
                ' before "{}"'.format(self.name(part)) if part else ' at the end'))
        self.at += 1
        return part

    @staticmethod
    def name(part):
        return part[1] if isinstance(part, tuple) else {'onlyif': 'only if'}.get(part, part)

    def read(self):
        thought = self.level(0)
        if self.next() is not None:
            raise ValueError('"{}" doesn\'t fit there. Try brackets, or a joining word before '
                             'it.'.format(self.name(self.next())))
        return thought

    def level(self, n):
        if n == len(LEVELS):
            return self.single()
        left = self.level(n + 1)
        while True:
            comma = self.next() == ','
            word = self.parts[self.at + comma] if self.at + comma < len(self.parts) else None
            if not isinstance(word, str) or word not in LEVELS[n]:
                return left
            self.at += comma + 1
            right = self.level(n + 1)
            if word == 'if':        # "A if B" means "if B then A"
                left, right = right, left
            left = Gate(LEVELS[n][word], (left, right))

    def single(self):
        part = self.take()
        if part == 'not':
            return Gate('NOT', (self.single(),))
        if part == '(':
            thought = self.level(0)
            self.take(')')
            return thought
        if part in ('if', 'unless'):
            first = self.level(2)
            if self.next() == ',':
                self.take()
            if self.next() == 'then':
                self.take()
            return Gate('IF' if part == 'if' else 'OR', (first, self.level(1)))
        if isinstance(part, str):
            raise ValueError('A fact is missing before "{}".'.format(self.name(part)))
        return part[1]


def read_thought(text):
    thought = Reader(text).read()
    count = len(facts(thought))
    if count > MOST:
        raise ValueError('That has {} facts, and the most I can check is {}.'.format(count, MOST))
    return thought


def facts(*thoughts):
    """Every fact, in the order it is first used."""
    found = []
    for thought in thoughts:
        for fact in ([thought] if isinstance(thought, str) else facts(*thought.inputs)):
            if fact not in found:
                found.append(fact)
    return found


def answer(thought, on):
    """Whether a thought is on, given the set of facts that are on."""
    if isinstance(thought, str):
        return thought in on
    return GATES[thought.name][1](*(answer(part, on) for part in thought.inputs))


def cases(names):
    """Every set of facts that could be on, starting with all of them."""
    for row in product((True, False), repeat=len(names)):
        yield {name for name, on in zip(names, row) if on}


def write(thought, inside=False):
    """A thought in words, with brackets that show how it was read."""
    if isinstance(thought, str):
        return '"{}"'.format(thought) if ' ' in thought else thought
    if thought.name == 'NOT':
        return 'NOT ' + write(thought.inputs[0], True)
    text = ' {} '.format(thought.name).join(write(part, True) for part in thought.inputs)
    if thought.name == 'IF':
        text = 'IF {} THEN {}'.format(*(write(part, True) for part in thought.inputs))
    return '({})'.format(text) if inside else text


def tree(thought, start='  ', branch='', below=''):
    """The gates as a tree, with the answer at the top and the facts at the ends."""
    lines = [start + branch + (thought if isinstance(thought, str) else thought.name)]
    if not isinstance(thought, str):
        for n, part in enumerate(thought.inputs, 1):
            last = n == len(thought.inputs)
            lines += tree(part, start + below, '└── ' if last else '├── ',
                          '    ' if last else '│   ')
    return lines


def table(thought):
    names, heads, rows = facts(thought), facts(thought), []
    if sum(len(name) + 2 for name in names) > 70:     # too wide, so use letters
        heads = 'ABCDE'[:len(names)]
        rows = ['  {} = {}'.format(head, name) for head, name in zip(heads, names)] + ['']
    widths = [max(3, len(head)) for head in heads]
    rows.append('  ' + '  '.join(h.ljust(w) for h, w in zip(heads, widths)) + '  ANSWER')
    for on in cases(names):
        rows.append('  ' + '  '.join(('on' if n in on else 'off').ljust(w)
                                     for n, w in zip(names, widths))
                    + '  ' + ('ON' if answer(thought, on) else 'off'))
    return rows


def verdict(thought):
    names = facts(thought)
    count, total = sum(answer(thought, on) for on in cases(names)), 2 ** len(names)
    if count == total:
        return 'Always on: it is true whatever the facts are.'
    if not count:
        return 'Never on: it contradicts itself.'
    return 'On in {} of {} cases.'.format(count, total)


def show(thought):
    print('READ AS\n  ' + write(thought))
    print('\nGATES\n' + '\n'.join(tree(thought)))
    if len(facts(thought)) <= MOST_SHOWN:
        print('\nTRUTH TABLE\n' + '\n'.join(table(thought)))
    print('\n' + verdict(thought))


def split_argument(text):
    """(reasons, ruling) if the last sentence starts with so or therefore, or None."""
    sentences = [s.strip() for s in re.split(r'\.(?=\s|$)|[;\n]', text) if s.strip()]
    found = re.match(r'(?:so|therefore)\b[\s,]*(.*)', sentences[-1], re.I) if sentences else None
    if not found:
        if len(sentences) > 1:
            raise ValueError('Start the last sentence with "so" to make it the ruling.')
        return None
    if len(sentences) == 1:
        raise ValueError('Give at least one reason before the ruling.')
    return [read_thought(s) for s in sentences[:-1]], read_thought(found[1])


def check(reasons, ruling):
    """(does the ruling follow, a case that breaks it or None, can the reasons all be on)."""
    names, possible = facts(*reasons, ruling), False
    if len(names) > MOST:
        raise ValueError('That has {} facts, and the most I can check is {}.'.format(
            len(names), MOST))
    for on in cases(names):
        if all(answer(reason, on) for reason in reasons):
            possible = True
            if not answer(ruling, on):
                return False, on, True
    return True, None, possible


def show_argument(reasons, ruling):
    for n, reason in enumerate(reasons, 1):
        print('REASON {}  {}'.format(n, write(reason)))
    print('RULING    {}\n'.format(write(ruling)))
    follows, broken, possible = check(reasons, ruling)
    if not possible:
        print('The reasons contradict each other: they can never all be true. '
              'Change one before you trust the ruling.')
    elif follows:
        print('IT FOLLOWS. Whenever every reason is true, the ruling is true.\n'
              'This checks the steps, not whether the reasons are true.')
    else:
        print('IT DOES NOT FOLLOW. Every reason can be true while the ruling is false:')
        for name in facts(*reasons, ruling):
            print('  {:<4}{}'.format('on' if name in broken else 'off', name))


def show_gates():
    for name, (meaning, gate) in GATES.items():
        print('{:<5} {}'.format(name, meaning))
        inputs = gate.__code__.co_argcount
        for row in product((True, False), repeat=inputs):
            print('      {:<9}-> {}'.format(' '.join('on' if on else 'off' for on in row),
                                            'on' if gate(*row) else 'off'))


# The flowcharts

COLORS = {'fact': 'fill:#274b8f,stroke:#0b1f4a,color:#ffffff',
          'gate': 'fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a',
          'ask': 'fill:#f6d32d,stroke:#8a5a00,color:#1a1a1a',
          'result': 'fill:#1e6b34,stroke:#0c3a1a,color:#ffffff'}


class Chart:
    def __init__(self, direction):
        self.lines, self.names, self.used = ['flowchart ' + direction], {}, []
        self.count = 0

    def node(self, text, kind, ends, again=False):
        """Add a box. With again, the same text shares one box."""
        if again and text in self.names:
            return self.names[text]
        self.count += 1
        number = 'n{}'.format(self.count)
        self.lines.append('    {}{}{}{}:::{}'.format(
            number, ends[0], text.replace('"', '#quot;'), ends[1], kind))
        if again:
            self.names[text] = number
        if kind not in self.used:
            self.used.append(kind)
        return number

    def link(self, start, end, label=''):
        self.lines.append('    {} -->{} {}'.format(
            start, '|{}|'.format(label) if label else '', end))

    def write(self):
        return '\n'.join(['```mermaid'] + self.lines + [
            '    classDef {} {}'.format(kind, COLORS[kind]) for kind in self.used] + ['```'])


def gate_chart(rules):
    """Wire {result: thought} into one flowchart. Shared facts and gates are drawn once."""
    chart, made = Chart('LR'), {}

    def wire(thought):
        if thought not in made:
            if isinstance(thought, str):
                made[thought] = chart.node(thought, 'fact', ('(["', '"])'))
            else:
                inputs = [wire(part) for part in thought.inputs]
                made[thought] = chart.node(thought.name, 'gate', ('{{"', '"}}'))
                labels = ('if', 'then') if thought.name == 'IF' else ('', '')
                for start, label in zip(inputs, labels):
                    chart.link(start, made[thought], label)
        return made[thought]

    for result, thought in rules.items():
        start = wire(thought)
        chart.link(start, chart.node(result, 'result', ('["', '"]')))
    return chart.write()


Ask = namedtuple('Ask', 'question yes no')   # each answer leads to another Ask or a result


def ask_chart(ask):
    chart = Chart('TD')

    def draw(step):
        if isinstance(step, str):
            return chart.node(step, 'result', ('["', '"]'), again=True)
        here = chart.node(step.question, 'ask', ('{"', '"}'))
        for label, after in (('yes', step.yes), ('no', step.no)):
            chart.link(here, draw(after), label)
        return here

    draw(ask)
    return chart.write()


def follow(ask, facts_on):
    """Walk a flowchart to its result. facts_on is the set of questions answered yes."""
    while not isinstance(ask, str):
        ask = ask.yes if ask.question in facts_on else ask.no
    return ask


# Rules the other programs already use: (title, where, note, {result: thought} or an Ask)
RULES = (
    ('Mood', '`Furnace.mood` in `mood_furnace.py`',
     'Light means under 440 g. Matched means two or more of the three elements share a row of '
     'the periodic table. Exactly one mood is on for any mix.', {
         'bright': 'light and matched',
         'steady': 'not light and matched',
         'tense': 'light and not matched',
         'low': 'not light and not matched'}),
    ('Genes and pairs', '`Purse.carried` and `Purse.bonded` in `cube_quest.py`',
     'You carry a trait if you have learned it or crafted it. A pair bonds when you carry both '
     'of its traits.', {
         'pair is bonded': '(first is learned or first is crafted) and '
                           '(second is learned or second is crafted)'}),
    ('Pair power', '`use_pair` in `cube_quest.py`',
     'A pair can remove one wrong option in each round.', {
         'pair removes an option': 'pair is bonded and not used this round '
                                   'and pair sees a wrong option'}),
    ('Does a move save the king?', '`Defence._problem` in `cube_quest.py`',
     'A move has to end the attack without putting the king beside the other king.', {
         'move works': 'not (king moves and lands beside black king) and '
                       '(takes attacker or king is not still in line)'}),
    ('Which behavior is it?', '`Defence._classify` in `cube_quest.py`',
     'Asked in this order, for a move that works. Guard is not here, because it comes before '
     'the attack.',
     Ask('Does it land on the attacker?', 'Capture',
         Ask('Does the king move?', 'Evade',
             Ask('Can the king take back on that square?', 'Shield', 'Sacrifice')))),
    ('How does an ending join a word?', '`add_suffix` in `word_engine.py`',
     'These are the main spelling rules. The program has smaller ones too, for Latin endings and '
     'for words such as dryness and agreeable.',
     Ask('Is the word irregular?', 'Use the form learned by heart',
         Ask('Does the ending start with a vowel or y?',
             Ask('Is the word short, ending in one vowel and one consonant?',
                 'Double the last letter',
                 Ask('Does the word end in e?', 'Drop the e',
                     Ask('Does it end in a consonant and y, before an ending without i?',
                         'Change y to i', 'Just join them'))),
             Ask('Does the word end in a consonant and y?', 'Change y to i',
                 'Just join them')))),
    ('Does the ruling follow?', '`check` in `logic_gates.py`',
     'How this program judges an argument, after looking at every case.',
     Ask('Is there a case where every reason is true?',
         Ask('Is the ruling false in any of those cases?', 'It does not follow', 'It follows'),
         'The reasons contradict each other')),
)


def page():
    """REASONING.md: the gates, then each rule as a flowchart."""
    out = ['# Reasoning', '',
           'Logic gates, and flowcharts of the rules the programs already use. '
           '`logic_gates.py` writes this page: `python logic_gates.py --page > REASONING.md`',
           '', 'Blue boxes are facts, yellow boxes are gates or questions, and green boxes are '
           'results.', '', '## 1 The gates', '',
           'A signal is on (true) or off (false).', '',
           '| Gate | Answer | on, on | on, off | off, on | off, off |',
           '| --- | --- | --- | --- | --- | --- |']
    for name, (meaning, gate) in GATES.items():
        if name == 'NOT':
            continue
        out.append('| {} | {} | {} |'.format(name, meaning.capitalize(), ' | '.join(
            'on' if gate(*row) else 'off' for row in product((True, False), repeat=2))))
    out += ['', 'NOT has one input, and is {}.'.format(GATES['NOT'][0])]
    for number, (title, where, note, rule) in enumerate(RULES, 2):
        out += ['', '## {} {}'.format(number, title), '', 'From {}. {}'.format(where, note), '']
        if isinstance(rule, Ask):
            out.append(ask_chart(rule))
        else:
            thoughts = {result: read_thought(text) for result, text in rule.items()}
            out += ['- **{}** = {}'.format(r, write(t)) for r, t in thoughts.items()]
            out += ['', gate_chart(thoughts)]
    return '\n'.join(out)


def think(text, chart=False):
    argument = split_argument(text)
    if argument and chart:
        reasons, ruling = argument
        joined = reasons[0]
        for reason in reasons[1:]:
            joined = Gate('AND', (joined, reason))
        print(gate_chart({'reasons lead to ruling': Gate('IF', (joined, ruling))}))
    elif argument:
        show_argument(*argument)
    elif chart:
        print(gate_chart({'answer': read_thought(text)}))
    else:
        show(read_thought(text))


def play():
    print('Type a thought, such as: light and not matched\n'
          'Or reasons and a ruling, such as: if it rains then it is wet. it rains. so it is wet\n'
          'Type gates to see every gate, or q to quit.')
    while True:
        try:
            text = input('\nThought: ').strip()
        except (EOFError, KeyboardInterrupt):
            text = 'q'
        if text.lower() == 'q':
            print('\nStopped.')
            return
        try:
            if text.lower() == 'gates':
                show_gates()
            elif text:
                think(text)
        except ValueError as error:
            print(error)


def main():
    parser = argparse.ArgumentParser(description='Turn thoughts into logic gates.')
    parser.add_argument('thought', nargs='*', help='a thought or an argument, in quotes')
    parser.add_argument('--chart', action='store_true',
                        help='write the thought as a Mermaid flowchart')
    parser.add_argument('--gates', action='store_true', help='show every gate')
    parser.add_argument('--page', action='store_true', help='write the REASONING.md page')
    args = parser.parse_args()
    if args.chart and not args.thought:
        parser.error('--chart needs a thought, in quotes')
    if args.gates:
        show_gates()
    elif args.page:
        print(page())
    elif args.thought:
        try:
            think(' '.join(args.thought), args.chart)
        except ValueError as error:
            parser.exit(1, '{}\n'.format(error))
    else:
        play()


if __name__ == '__main__':
    main()
