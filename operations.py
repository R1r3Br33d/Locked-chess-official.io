"""Operations: work out + * % / - one step at a time.

Every sum is shown on four levels. The operation is the symbol, its procedure is
the list of steps, each action is one step done with the numbers, and the task
is the finished answer.

    python operations.py "118 / 10"   work out one sum (keep the quotes)
    python operations.py              solve five tasks, one for each operation
    python operations.py --seed 7     repeat a particular set of tasks

Numbers are whole, from 0 up to 12 digits.
"""
import argparse
import csv
import random
import re
from pathlib import Path

DIGITS, DECIMALS = 12, 4
PLACES = ('ones', 'tens', 'hundreds', 'thousands', 'ten thousands', 'hundred thousands',
          'millions', 'ten millions', 'hundred millions', 'billions', 'ten billions',
          'hundred billions')

# symbol: (name, what it does, procedure)
OPERATIONS = {
    '+': ('add', 'puts amounts together',
          ('Line the numbers up by place.', 'Add each column, starting with the ones.',
           'Carry any ten to the next column.')),
    '*': ('multiply', 'counts equal groups',
          ('Split the second number by place.', 'Multiply the first number by each part.',
           'Add the parts together.')),
    '%': ('remainder', 'finds what is left after equal sharing',
          ('Take the digits one at a time, from the left.',
           'See how many times the second number fits.',
           'Stop after the last digit. What is left is the answer.')),
    '/': ('divide', 'shares into equal parts',
          ('Take the digits one at a time, from the left.',
           'See how many times the second number fits.',
           'Join what is left to the next digit.', 'After the last digit, go on with zeros.')),
    '-': ('subtract', 'takes one amount from another',
          ('Line the numbers up by place.', 'Subtract each column, starting with the ones.',
           'Borrow a ten if the top digit is too small.'))}

TASKS = {'+': 'One box holds {a} {x} atoms and another holds {b}. How many is that altogether?',
         '*': 'There are {a} boxes with {b} {x} atoms in each. How many atoms is that?',
         '%': '{a} {x} atoms are packed {b} to a box. How many do not fill a box?',
         '/': '{a} {x} atoms are shared equally among {b} boxes. How many go in each?',
         '-': 'A box holds {a} {x} atoms and {b} are taken out. How many stay in?'}


def columns(a, b):
    """The digits of two numbers in pairs, starting with the ones."""
    size = max(len(str(a)), len(str(b)))
    return zip(PLACES + ('trillions',), *(map(int, reversed(str(n).zfill(size))) for n in (a, b)))


def add(a, b):
    actions, digits, carry = [], [], 0
    for place, x, y in columns(a, b):
        total = x + y + carry
        step = '{}: {} + {}{} = {}'.format(place, x, y, ' + 1 carried' if carry else '', total)
        carry = total // 10
        digits.append(total % 10)
        actions.append(step + (', write {} and carry 1'.format(total % 10) if carry else ''))
    if carry:
        digits.append(1)
        actions.append('write the last 1 in front')
    return actions, int(''.join(map(str, reversed(digits))))


def subtract(a, b):
    if a < b:
        actions, result = subtract(b, a)
        return ['{} is the smaller number, so work out {} - {} and make it negative'.format(
            a, b, a)] + actions, -result
    actions, digits, borrowed = [], [], 0
    for place, x, y in columns(a, b):
        top, note = x - borrowed, ' (1 was borrowed)' if borrowed else ''
        borrowed = int(top < y)
        if borrowed:
            top, note = top + 10, note + ' (borrow 10)'
        digits.append(top - y)
        actions.append('{}: {} - {} = {}{}'.format(place, top, y, top - y, note))
    return actions, int(''.join(map(str, reversed(digits))))


def multiply(a, b):
    parts = [int(d) * 10 ** n for n, d in enumerate(reversed(str(b))) if d != '0'][::-1]
    actions = ['{} * {} = {}'.format(a, part, a * part) for part in parts]
    if not parts:
        return ['{} groups of 0 make 0'.format(a)], 0
    if len(parts) > 1:
        actions.append(' + '.join(str(a * part) for part in parts)
                       + ' = {}'.format(sum(a * part for part in parts)))
    return actions, sum(a * part for part in parts)


def share(a, b):
    """Divide digit by digit. Returns (actions, whole part, what is left)."""
    actions, whole, left = [], 0, 0
    for digit in str(a):
        left = left * 10 + int(digit)
        fits = left // b
        if whole or fits:
            actions.append('{} fits {} times into {}, left {}'.format(
                b, fits, left, left - fits * b))
        whole, left = whole * 10 + fits, left % b
    if not actions:
        actions.append('{} fits 0 times into {}, left {}'.format(b, a, a))
    return actions, whole, left


def divide(a, b):
    """Returns (actions, the answer as text, whether it is exact)."""
    actions, whole, left = share(a, b)
    decimals = ''
    while left and len(decimals) < DECIMALS:
        left *= 10
        decimals += str(left // b)
        actions.append('decimal {}: {} fits {} times into {}, left {}'.format(
            len(decimals), b, left // b, left, left % b))
        left %= b
    return actions, '{}{}'.format(whole, '.' + decimals if decimals else ''), not left


def solve(a, symbol, b):
    """Returns (actions, answer as text, a way to check it)."""
    if symbol == '+':
        actions, result = add(a, b)
        return actions, str(result), '{} - {} = {}'.format(result, b, a)
    if symbol == '-':
        actions, result = subtract(a, b)
        return actions, str(result), '{} + {} = {}'.format(result, b, a)
    if symbol == '*':
        actions, result = multiply(a, b)
        return actions, str(result), ('{} / {} = {}'.format(result, b, a) if b else
                                      'anything times 0 is 0')
    if b == 0:
        raise ValueError('Nothing can be divided by 0, because no number of zeros makes {}.'.format(
            a) if a else '0 / 0 has no single answer.')
    actions, whole, left = share(a, b)
    check = '{} * {} + {} = {}'.format(whole, b, left, a)
    if symbol == '%':
        return actions, str(left), check
    actions, result, exact = divide(a, b)
    return actions, result if exact else result + '... (it goes on)', check


def show(a, symbol, b):
    title, meaning, procedure = OPERATIONS[symbol]
    actions, answer, check = solve(a, symbol, b)
    print('\nOPERATION  {}  {}: {}'.format(symbol, title, meaning))
    print('\nPROCEDURE')
    for number, step in enumerate(procedure, 1):
        print('  {}. {}'.format(number, step))
    print('\nACTION')
    for action in actions:
        print('  ' + action)
    print('\nTASK  {} {} {} = {}'.format(a, symbol, b, answer))
    print('  Check: ' + check)


def make_task(symbol, rng, elements):
    """Returns (question, first number, second number, answer)."""
    b = rng.randint(3, 12)
    if symbol == '*':
        a = rng.randint(3, 40)
    elif symbol == '/':
        a = b * rng.randint(3, 40)
    elif symbol == '%':
        a = b * rng.randint(3, 40) + rng.randint(1, b - 1)
    else:
        a, b = sorted(rng.sample(range(12, 400), 2), reverse=True)
    question = TASKS[symbol].format(a=a, b=b, x=rng.choice(elements))
    return question, a, b, solve(a, symbol, b)[1]


def read(prompt):
    answer = input(prompt).strip().lower()
    if answer == 'q':
        raise EOFError
    return answer


def play(rng):
    with open(Path(__file__).with_name('elements.csv'), encoding='utf-8', newline='') as f:
        elements = [row['name'].lower() for row in csv.DictReader(f)]
    print('Five tasks, one for each operation. Type q to quit.')
    symbols = rng.sample(sorted(OPERATIONS), len(OPERATIONS))
    done = right = 0
    try:
        for symbol in symbols:
            question, a, b, answer = make_task(symbol, rng, elements)
            print('\nTASK {}: {}'.format(done + 1, question))
            first = True
            while True:
                choice = read('  Which operation (+ * % / -)? ')
                if choice == symbol:
                    break
                if choice in OPERATIONS:
                    first = False
                    print('  Not that one: {} {}.'.format(choice, OPERATIONS[choice][1]))
            reply = read('  {} {} {} = '.format(a, symbol, b))
            if reply == answer:
                print('  Right.')
            else:
                first = False
                print('  Not quite. Here is how it works:')
                show(a, symbol, b)
            done, right = done + 1, right + first
    except (EOFError, KeyboardInterrupt):
        print('\nStopped.')
    print('\nRight first time: {} of {}'.format(right, done))


def main():
    parser = argparse.ArgumentParser(description='Work out + * %% / - one step at a time.')
    parser.add_argument('sum', nargs='*', help='a sum in quotes, such as "118 / 10"')
    parser.add_argument('--seed', type=int, help='repeat a particular set of tasks')
    args = parser.parse_args()
    if not args.sum:
        play(random.Random(args.seed))
        return
    found = re.fullmatch(r'\s*([0-9]{1,%d})\s*([-+*/%%])\s*([0-9]{1,%d})\s*' % (DIGITS, DIGITS),
                         ' '.join(args.sum))
    if not found:
        parser.error('write two whole numbers with + * % / or - between them, in quotes, '
                     'such as "6 * 7"')
    try:
        show(int(found[1]), found[2], int(found[3]))
    except ValueError as error:
        parser.exit(1, '{}\n'.format(error))


if __name__ == '__main__':
    main()
