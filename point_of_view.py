"""Point of view: name who is speaking, and retell it as 1st, 2nd or 3rd person.

    python point_of_view.py "I walk my dog."    tell it from every point of view
    python point_of_view.py --table             see all the pronouns
    python point_of_view.py --rules             how the point of view is found and changed

    1st person   the one who speaks        I, we
    2nd person   the one spoken to         you
    3rd person   anyone else               he, she, it, they, a name or a thing

Words inside "quotes" belong to whoever says them, so they are left alone.
"""
import argparse
import re
from collections import namedtuple

import sentence_sorter as sorter
from word_bonds import HANDS, PAST
from word_engine import UNCHANGED, add_suffix

Person = namedtuple('Person', 'person number subject object own owned self be was have')
PEOPLE = {
    'I': Person('1st', 'one', 'I', 'me', 'my', 'mine', 'myself', 'am', 'was', 'have'),
    'we': Person('1st', 'many', 'we', 'us', 'our', 'ours', 'ourselves', 'are', 'were', 'have'),
    'you': Person('2nd', 'one', 'you', 'you', 'your', 'yours', 'yourself', 'are', 'were', 'have'),
    'you all': Person('2nd', 'many', 'you', 'you', 'your', 'yours', 'yourselves', 'are', 'were',
                      'have'),
    'he': Person('3rd', 'one', 'he', 'him', 'his', 'his', 'himself', 'is', 'was', 'has'),
    'she': Person('3rd', 'one', 'she', 'her', 'her', 'hers', 'herself', 'is', 'was', 'has'),
    'it': Person('3rd', 'one', 'it', 'it', 'its', 'its', 'itself', 'is', 'was', 'has'),
    'they': Person('3rd', 'one', 'they', 'them', 'their', 'theirs', 'themself', 'are', 'were',
                   'have'),
    'they all': Person('3rd', 'many', 'they', 'them', 'their', 'theirs', 'themselves', 'are',
                       'were', 'have')}
ROLES = ('subject', 'object', 'own', 'owned', 'self')
WHO = {word.lower(): name for name in reversed(list(PEOPLE)) for word in PEOPLE[name][2:7]}
WHO.update({'themselves': 'they', 'you': 'you', 'yourselves': 'you all'})
SOLO = {'he', 'she', 'it'}                        # their verbs end in -s: she walks
MODALS = set('can could will would shall should must may might'.split())
SENSES = set('see hear watch feel let make help have'.split())    # I saw you run
NOT_SURE = ('adjectives', 'nouns')     # after I or she, these are verbs: I clean, she tries
PAST_CUES = {'yesterday', 'ago', 'last'}
TOKEN = re.compile(r"\w+(?:['-]\w+)*|[^\w\s]")    # the same words as the sentence sorter
SHORT = {'am': "'m", 'is': "'s", 'are': "'re", 'have': "'ve", 'has': "'s", 'will': "'ll",
         'would': "'d"}
NOT = {'can': "can't", 'will': "won't", 'shall': "shan't"}


class Part:
    """One word, with where it was written and what it does."""

    def __init__(self, word, token, first):
        self.text, self.type, self.group = word.text, word.type, word.group
        self.low, self.token, self.first = word.text.lower(), token, first
        self.quoted, self.who, self.role, self.gone = False, None, None, False


class Story:
    """A text with its people found."""

    def __init__(self, text, lists=sorter.Sorter()):
        self.text = text.replace('\u2019', "'")
        self.tokens = list(TOKEN.finditer(self.text))
        self.parts, self.phrase = [], []
        group = []
        for number, token in enumerate(self.tokens):
            words = sorter.split(token.group())
            group += [(word, number) for word in words]
            if token.group() in '.!?' or number == len(self.tokens) - 1:
                labels = lists.label(' '.join(word for word, _ in group))
                self.parts += [Part(label, at, i == 0)
                               for i, (label, (_, at)) in enumerate(zip(labels, group))]
                group = []
        self.mark_quotes()
        self.past = any(part.low in PAST and part.low not in HANDS or part.low in PAST_CUES
                        or part.low in ('was', 'were', 'did') for part in self.parts)
        for i, part in enumerate(self.parts):
            if part.low in WHO and not part.quoted:
                part.who = WHO[part.low]
                part.role = self.role(i)
                after = self.near(i, 1)
                if part.role == 'subject' and after is not None and self.turned(i) is None and (
                        self.parts[after].type in NOT_SURE):
                    self.parts[after].type, self.parts[after].group = 'verbs', 'action'
        self.main = self.find_main()

    def mark_quotes(self):
        open_now = False
        for part in self.parts:
            if part.text in ('"', '\u201c', '\u201d'):
                open_now = part.text == '\u201c' or part.text == '"' and not open_now
                part.quoted = True
            part.quoted = part.quoted or open_now

    def near(self, i, step):
        """The next word in one direction, stepping over adverbs. None at the edge."""
        i += step
        while 0 <= i < len(self.parts) and self.parts[i].type == 'adverbs' and (
                self.parts[i].group != 'question'):
            i += step
        return i if 0 <= i < len(self.parts) and self.parts[i].type != 'mark' else None

    def turned(self, i):
        """The helper in front of word i in a question: do you, am I. Otherwise None."""
        at = i - 1
        if at < 0 or self.parts[at].low == 'not' and at < 1:
            return None
        at -= self.parts[at].low == 'not'           # don't you
        verb = self.parts[at]
        if verb.type != 'verbs' or verb.group not in ('being', 'helping') and (
                verb.low not in ('do', 'does', 'did', 'have', 'has', 'had')):
            return None
        before = self.near(at, -1)
        if before is not None and (self.parts[before].type in ('nouns', 'determiners')
                                   or self.parts[before].type == 'pronouns'
                                   and self.parts[before].group != 'question'):
            return None
        return at

    def role(self, i):
        part = self.parts[i]
        roles = [role for role in ROLES
                 if getattr(PEOPLE[part.who], role).lower() == part.low]
        if len(roles) == 1:
            return roles[0]
        if set(roles) == {'own', 'owned'}:                                  # his, its
            return 'own' if part.type == 'determiners' else 'owned'
        if set(roles) == {'object', 'own'}:                                 # her
            return 'own' if part.type == 'determiners' else 'object'
        after, before = self.near(i, 1), i - 1
        if self.turned(i) is not None:                                      # you, it
            return 'subject'
        if after is None or self.parts[after].type != 'verbs':
            starts = part.first or self.parts[before].type in ('mark', 'conjunctions')
            joined = i + 2 < len(self.parts) and self.parts[i + 1].low == 'and'
            acts = after is not None and self.parts[after].type in NOT_SURE
            return 'subject' if starts and (joined or acts) else 'object'
        verbs = set(verb_forms(self.parts[before].low)) if before >= 0 else set()
        if any(verb in HANDS and HANDS[verb][1] == 3 for verb in verbs):
            return 'object'                         # I gave you money
        sensed = SENSES & verbs
        plain = self.parts[after].low in HANDS and self.parts[after].group != 'helping'
        return 'object' if sensed and plain else 'subject'

    def find_main(self):
        """The person the story follows: I or we first, then you, then he, she or they."""
        people = [part for part in self.parts if part.who]
        for wanted in (('I', 'we'), ('you', 'you all')):
            found = [part.who for part in people if part.who in wanted]
            if found:
                if 'you all' in found:
                    return 'you all'
                return 'I' if 'I' in found else found[0]
        self.phrase = self.first_doer()
        named = [part for part in people if part.who != 'it' or self.phrase]
        if self.phrase:                             # Mary walks to her house
            after = [part for part in named if part.token > self.phrase[-1].token
                     and part.role != 'object']
            for part in self.phrase:
                part.role = 'name'
            return after[0].who if after else 'they all' if self.many() else 'name'
        doers = [part for part in named if part.role == 'subject'] or named
        return doers[0].who if doers else None

    def first_doer(self):
        """The words before the first verb, if they name someone or something."""
        found = []
        for part in self.parts:
            if part.quoted:
                return []
            if part.type == 'verbs':
                named = found and found[-1].type == 'nouns'
                return found if named and part.group != 'question' else []
            if part.type not in ('determiners', 'adjectives', 'nouns') or part.who:
                return []
            found.append(part)
        return []

    def many(self):
        """Whether the first doer is more than one, by its verb or else by its own -s."""
        verb = self.parts[self.parts.index(self.phrase[-1]) + 1].low
        if verb in ('are', 'were', 'have', 'do'):
            return True
        if verb in ('is', 'was', 'has', 'does') or verb.endswith('s') and verb not in HANDS:
            return False
        if verb in HANDS and verb not in PAST and verb not in UNCHANGED:
            return True                             # the small cats sleep
        return self.phrase[-1].text.islower() and bool(
            re.search('[^siu]s$', self.phrase[-1].low))

    def person(self):
        """1st, 2nd or 3rd, by who tells the story."""
        return PEOPLE[self.main].person if self.main in PEOPLE else '3rd'

    def clues(self):
        """The words that show the point of view."""
        found = [part.text if part.text == 'I' else part.low for part in self.parts
                 if part.who and PEOPLE[part.who].person == self.person()]
        if self.phrase:
            found.insert(0, ' '.join(part.text for part in self.phrase))
        return list(dict.fromkeys(found))

    def targets(self):
        """Every other way to tell it: the people the main person can become."""
        if self.main is None:
            return []
        if self.main in ('I', 'he', 'she', 'it', 'name'):
            names = ['I', 'you', 'he', 'she', 'they']
        elif self.main in ('we', 'they all'):
            names = ['we', 'you all', 'they all']
        else:                                       # you and they can be one or many
            names = ['I', 'we', 'you', 'he', 'she', 'they']
        if self.person() == '3rd':
            return [name for name in names if PEOPLE[name].person != '3rd']
        return [name for name in names if PEOPLE[name].person != self.person()]

    def retell(self, target):
        """The same text with the main person turned into another one."""
        swap = {self.main: target}
        plural = {'1st': 'we', '2nd': 'you all', '3rd': 'they all'}[PEOPLE[target].person]
        if self.main == 'I':
            swap['we'] = plural
            swap['you'] = swap['you all'] = 'I' if target == 'you' else 'they'
        elif self.main == 'we':
            swap['you'] = swap['you all'] = 'we' if target == 'you all' else 'they all'
        elif self.main in ('you', 'you all'):
            swap['you'] = swap['you all'] = target
        words = [part.text for part in self.parts]
        doing = None                                # the main person, if they act in this clause
        for i, part in enumerate(self.parts):
            if part.type == 'conjunctions' or part.text in '.!?;':
                after = self.near(i, 1)
                if after is None or self.parts[after].type != 'verbs':
                    doing = None
            if part.role == 'name':
                doing = self.main
                words[i] = PEOPLE[target].subject if part is self.phrase[0] else ''
                if part is self.phrase[-1]:
                    self.agree(words, i, self.main if self.main in PEOPLE else 'it', target)
                continue
            if part.who not in swap or part.quoted:
                continue
            if part.role == 'object' and doing == part.who and self.person() == '3rd':
                continue                            # he told him: two different people
            new = swap[part.who]
            words[i] = getattr(PEOPLE[new], part.role)
            if part.role == 'subject':
                doing = part.who
                self.agree(words, i, part.who, new)
        return self.write(words)

    def agree(self, words, i, old, new):
        """Change the verbs that belong to subject i."""
        before, after = i - 1, i + 1
        joined = {self.parts[at].low for at in (before, after) if 0 <= at < len(self.parts)}
        if joined & {'and', 'or', 'nor'} and self.with_partner(i):
            return                                  # my friend and I walk
        at = self.turned(i)
        if at is not None:
            words[at] = conjugate(self.parts[at].low, old, new, self.past)
            return
        at = self.near(i, 1)
        if at is not None and self.parts[at].type != 'verbs':
            return
        while at is not None:
            verb = self.parts[at]
            words[at] = conjugate(verb.low, old, new, self.past)
            if verb.group in ('helping', 'being') and self.helps(at):
                return
            at = self.next_verb(at)

    def with_partner(self, i):
        """Whether a second doer shares the verb: you and I, my friend and I."""
        for step in (-1, 1):
            at = i + step
            if 0 < at < len(self.parts) - 1 and self.parts[at].low in ('and', 'or', 'nor'):
                other = at + step
                if step > 0:
                    while other < len(self.parts) and self.parts[other].type in ('determiners',
                                                                                 'adjectives'):
                        other += 1
                if other < len(self.parts) and self.parts[other].type in ('nouns', 'pronouns'):
                    beyond = other + 1
                    if step > 0:
                        return beyond < len(self.parts) and self.parts[beyond].type == 'verbs'
                    start = other
                    while start >= 0 and self.parts[start].type in ('determiners', 'adjectives',
                                                                    'nouns', 'pronouns'):
                        start -= 1
                    return start < 0 or self.parts[start].type in ('mark', 'conjunctions')
        return False

    def helps(self, at):
        """Whether this helper has another verb after it: have eaten, will go."""
        after = self.near(at, 1)
        return after is not None and self.parts[after].type == 'verbs'

    def next_verb(self, at):
        """A second verb with the same subject: she eats and sleeps."""
        for i in range(at + 1, len(self.parts)):
            part = self.parts[i]
            if part.type == 'particle' or part.text in '.!?;' or part.type == 'verbs':
                return None
            if part.low in ('and', 'or', 'but'):
                after = self.near(i, 1)
                if after is None or self.parts[after].who:
                    return None
                if self.parts[after].type == 'verbs' or (
                        i == at + 1 and self.parts[after].low in HANDS):    # eat and sleep
                    return after
        return None

    def write(self, words):
        """Put the words back where they were, with the same spaces and marks."""
        text, last = [], 0
        for number, token in enumerate(self.tokens):
            here = [(part, word) for part, word in zip(self.parts, words) if part.token == number]
            new = join([word for _, word in here], "'" in token.group())
            if [part.text for part, _ in here] == [word for _, word in here]:
                new = token.group()
            elif here[0][0].first and here[0][0].text[:1].isupper():
                new = new[:1].upper() + new[1:]
            gap = self.text[last:token.start()]
            text.append(gap + new if new else '')
            last = token.end()
        told = ''.join(text) + self.text[last:]
        if "n't" in self.text:                      # there is no "amn't"
            told = re.sub(r'\bI am not\b', "I'm not", told)
            told = re.sub(r'\b([Aa])m not I\b', r"\1ren't I", told)
        return re.sub(r'\b(I|me) and (you|him|her|them)\b', swap_order, told)


def swap_order(found):
    return '{} and {}'.format(found.group(2), found.group(1))


def verb_forms(low):
    return [low, PAST.get(low, low)] + [base for base, _ in sorter.bases(low)]


def conjugate(verb, old, new, past=False):
    """Change a verb from one person's form to another's: I walk, she walks."""
    if verb in ('am', 'is', 'are'):
        return PEOPLE[new].be
    if verb in ('was', 'were'):
        return PEOPLE[new].was
    if verb in ('have', 'has'):
        return PEOPLE[new].have
    if verb in ('do', 'does'):
        return 'does' if new in SOLO else 'do'
    if verb in MODALS or (old in SOLO) == (new in SOLO):
        return verb
    if old in SOLO:
        if not verb.endswith('s') or verb.endswith('ss'):
            return verb                             # she walked
        known = [base for base, _ in sorter.bases(verb) if base in HANDS or any(
            kind == 'verbs' for kind, _ in sorter.load().get(base, []))]
        if known:
            return known[-1] if verb.endswith('ies') else known[0]
        if verb.endswith('ies') and len(verb) > 4:
            return verb[:-3] + 'y'
        return verb[:-2] if re.search('(?:s|x|z|ch|sh|o)es$', verb) else verb[:-1]
    if verb in UNCHANGED and past or verb in PAST or verb in sorter.IRREGULAR:
        return verb                                 # I ran, and I cut it yesterday
    if verb.endswith('ed') and verb not in HANDS and any(
            kinds == ('verbs',) for _, kinds in sorter.bases(verb)) and len(verb) > 4:
        return verb
    return add_suffix(verb, 's')[0]


def join(words, short):
    """Put a shortened form back together: I'm, she's, they don't."""
    words = [word for word in words if word]
    if not short or len(words) != 2:
        return ' '.join(words)
    first, second = words
    if second == 'not':
        return 'am not' if first == 'am' else NOT.get(first, first + "n't")
    return first + SHORT.get(second, ' ' + second)


# ---- showing

def name_of(name):
    person = PEOPLE[name]
    return '{} {}'.format(person.person, person.subject)


def view(text):
    """One line that names the point of view, for other programs to use."""
    story = Story(text)
    if story.main is None:
        return None
    return '{} person: {}'.format(story.person(), ', '.join(story.clues()))


def show(text):
    story = Story(text)
    if not story.parts:
        raise ValueError('Type a sentence, such as: I walk my dog.')
    print('\n  {:<10}{}'.format('TEXT', text.strip()))
    if story.main is None:
        print('  {:<10}{}'.format('POV', '3rd person, with nobody in it to follow'))
        return
    print('  {:<10}{} person: {}\n'.format('POV', story.person(), ', '.join(story.clues())))
    for name in story.targets():
        print('  {:<10}{}'.format(name_of(name), story.retell(name).strip()))
    others = {part.who for part in story.parts if part.who and part.role != 'name'}
    if story.main in ('I', 'we') and others & {'you', 'you all'}:
        print('\n  NOTE      As 2nd person, "I" and "you" trade places. As 3rd person, "you" is'
              '\n            also "they", so it can be hard to tell the two apart.')


def show_table():
    print('\n  {:<13}{:<10}{:<9}{:<8}{:<9}{:<12}{}'.format(
        '', 'subject', 'object', 'own', 'owned', 'self', 'verbs'))
    for person in PEOPLE.values():
        ending = 'walks' if person.have == 'has' else 'walk'
        print('  {:<13}{:<10}{:<9}{:<8}{:<9}{:<12}{}'.format(
            '{} {}'.format(person.person, person.number), person.subject, person.object,
            person.own, person.owned, person.self,
            ', '.join((person.be, person.was, person.have, ending))))


def show_rules():
    print("""
  TO FIND THE POINT OF VIEW
  1. Leave out the words inside quotes. They belong to whoever says them.
  2. Is there an I, me, my, we, us or our? It is 1st person.
  3. If not, is there a you or your? It is 2nd person.
  4. If not, it is 3rd person.

  TO CHANGE IT
  1. Choose the person the text follows.
  2. Change every word for that person, keeping its job: I > she, me > her, my > her.
  3. Make their verbs match: I walk > she walks, I am > she is.
  4. Leave everyone else as they are, but let I and you trade places.""")


def play():
    print('Type a sentence to tell it from every point of view.')
    print('Also: table, rules, or q to stop.')
    while True:
        text = input('\nSentence: ').strip()
        if text.lower() in ('', 'q'):
            return
        if text.lower() == 'table':
            show_table()
        elif text.lower() == 'rules':
            show_rules()
        else:
            show(text)


def main():
    parser = argparse.ArgumentParser(description='Name the point of view, and change it.')
    parser.add_argument('text', nargs='*', help='a sentence or two')
    parser.add_argument('--table', action='store_true', help='show every pronoun')
    parser.add_argument('--rules', action='store_true', help='how it is found and changed')
    args = parser.parse_args()
    try:
        if args.table:
            show_table()
        elif args.rules:
            show_rules()
        elif args.text:
            show(' '.join(args.text))
        else:
            play()
    except ValueError as problem:
        raise SystemExit(str(problem))
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')


if __name__ == '__main__':
    main()
